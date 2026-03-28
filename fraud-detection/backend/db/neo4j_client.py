from neo4j import GraphDatabase
from config import settings
import logging

logger = logging.getLogger(__name__)

class Neo4jClient:
    def __init__(self):
        self.driver = None
        if settings.NEO4J_URI and settings.NEO4J_USER and settings.NEO4J_PASSWORD:
            try:
                self.driver = GraphDatabase.driver(
                    settings.NEO4J_URI, 
                    auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
                )
                self.driver.verify_connectivity()
                logger.info("Connected to Neo4j successfully")
            except Exception as e:
                logger.error(f"Failed to connect to Neo4j: {e}")
                self.driver = None
        else:
            logger.warning("Neo4j credentials not found. Graph functionality will be disabled.")

    def close(self):
        if self.driver:
            self.driver.close()

    def query(self, cypher, parameters=None):
        if not self.driver:
            return None
        with self.driver.session() as session:
            return session.run(cypher, parameters)

neo4j_client = Neo4jClient()

def get_neo4j():
    return neo4j_client
