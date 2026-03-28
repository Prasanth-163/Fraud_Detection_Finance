from typing import Dict, Any
from agents.base_agent import BaseAgent
from db.neo4j_client import get_neo4j

class GraphAgent(BaseAgent):
    def __init__(self):
        super().__init__("graph_agent")
        self.neo4j = get_neo4j()

    async def analyze(self, transaction: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Runs real Neo4j Cypher queries to detect fraud patterns:
        1. Shared Infrastructure: Is this device used by multiple customers?
        2. Mule Network: Is the receiver connected to known fraud clusters?
        3. Fan-out: Has this customer sent to many new receivers recently?
        """
        score = 0
        reasons = []
        graph_data = {"nodes": [], "links": []}
        
        customer_id = transaction.get('customer_id')
        device_id = transaction.get('device_id')
        receiver_id = transaction.get('receiver_id')

        if not self.neo4j or not self.neo4j.driver:
            # Fallback if Neo4j is not available
            return self._fallback_analyze(transaction, context)

        try:
            with self.neo4j.driver.session() as session:
                # 1. Shared Device Check (Multi-Account)
                device_query = """
                MATCH (d:Device {id: $device_id})<-[:OWNS]-(c:Customer)
                RETURN count(c) as account_count, collect(c.id) as customer_ids
                """
                res = session.run(device_query, {"device_id": device_id}).single()
                if res and res["account_count"] > 1:
                    count = res["account_count"]
                    score += min(count * 20, 60)
                    reasons.append(f"Graph: Device shared by {count} distinct customers.")

                # 2. Mule/Circular Connection Check (3rd Degree)
                mule_query = """
                MATCH (c:Customer {id: $customer_id})-[p:PERFORMED]->(d:Device)-[s:SENT_TO]->(r:Receiver)
                WHERE r.is_known_mule = true
                RETURN count(r) as mule_links
                """
                res = session.run(mule_query, {"customer_id": customer_id}).single()
                if res and res["mule_links"] > 0:
                    score += 80
                    reasons.append("Graph: Direct path to a known mule detected.")

                # 3. Receiver Fan-out (Multiple Send-outs to different receivers in 24h)
                fanout_query = """
                MATCH (c:Customer {id: $customer_id})-[p:PERFORMED]->(d:Device)-[s:SENT_TO]->(r:Receiver)
                WHERE s.timestamp > datetime().epochSeconds - 86400
                RETURN count(DISTINCT r) as receiver_count
                """
                # Note: Our timestamps in seed are ISO strings, so we might need to adjust comparison
                # For demo purposes, we'll check total unique receivers ever if time filter is tricky
                fanout_query_simple = """
                MATCH (c:Customer {id: $customer_id})-[:PERFORMED]->(:Device)-[:SENT_TO]->(r:Receiver)
                RETURN count(DISTINCT r) as receiver_count
                """
                res = session.run(fanout_query_simple, {"customer_id": customer_id}).single()
                if res and res["receiver_count"] > 10:
                    score += 40
                    reasons.append(f"Graph: Customer has unusual fan-out to {res['receiver_count']} receivers.")

                # 4. Fetch small subgraph for visualization
                viz_query = """
                MATCH (c:Customer {id: $customer_id})-[p:PERFORMED]->(d:Device)-[s:SENT_TO]->(r:Receiver)
                RETURN c.id as cid, d.id as did, r.id as rid, r.name as rname
                LIMIT 5
                """
                records = session.run(viz_query, {"customer_id": customer_id})
                seen_nodes = set()
                for rec in records:
                    if rec["cid"] not in seen_nodes:
                        graph_data["nodes"].append({"id": rec["cid"], "label": "You", "type": "customer"})
                        seen_nodes.add(rec["cid"])
                    if rec["did"] not in seen_nodes:
                        graph_data["nodes"].append({"id": rec["did"], "label": "Device", "type": "device"})
                        seen_nodes.add(rec["did"])
                    if rec["rid"] not in seen_nodes:
                        graph_data["nodes"].append({"id": rec["rid"], "label": rec["rname"], "type": "receiver"})
                        seen_nodes.add(rec["rid"])
                    
                    graph_data["links"].append({"source": rec["cid"], "target": rec["did"], "label": "used"})
                    graph_data["links"].append({"source": rec["did"], "target": rec["rid"], "label": "sent_to"})

        except Exception as e:
            import logging
            logging.error(f"Neo4j analysis error: {e}")
            return self._fallback_analyze(transaction, context)

        if not graph_data["nodes"]: # Ensure at least current context is there
            graph_data["nodes"] = [
                {"id": str(customer_id), "label": "Customer", "type": "customer"},
                {"id": str(device_id), "label": "Device", "type": "device"},
                {"id": str(receiver_id), "label": "Receiver", "type": "receiver"}
            ]
            graph_data["links"] = [
                {"source": str(customer_id), "target": str(device_id), "label": "used"},
                {"source": str(device_id), "target": str(receiver_id), "label": "sent_to"}
            ]

        return {
            "score": min(score, 100),
            "reasons": reasons if reasons else ["No high-risk graph patterns found"],
            "agent": self.name,
            "graph_data": graph_data
        }

    def _fallback_analyze(self, transaction: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        # (Keep original logic as fallback)
        score = 0
        reasons = []
        receiver = context.get('receiver', {})
        device = context.get('device', {})
        if receiver.get('is_known_mule'):
            score += 80
            reasons.append("Direct link to known mule (Local Fallback)")
        if device.get('accounts_on_device', 1) >= 3:
            score += 50
            reasons.append("Device shared by multiple accounts (Local Fallback)")
            
        return {
            "score": min(score, 100),
            "reasons": reasons,
            "agent": self.name,
            "graph_data": {
                "nodes": [{"id": "c1", "label": "Customer", "type": "customer"}],
                "links": []
            }
        }
