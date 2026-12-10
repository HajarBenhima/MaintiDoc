"""Serveur MCP de maintenance (L3.2), sur la base fictive data/maintenance.db.

Lancement (le client du graphe le démarre lui-même, transport stdio) :
    python -m maintidoc.maintenance.server

Chaque outil reçoit `identity` (jeton signé, voir security.py) : le serveur vérifie
l'identité et les droits à CHAQUE appel, sans faire confiance au client.
create_ticket exige en plus un jeton d'approbation lié au contenu exact du ticket ; un même
jeton ne crée qu'un seul ticket (idempotence).
"""
from mcp.server.fastmcp import FastMCP

from maintidoc.maintenance.store import Store

mcp = FastMCP("maintenance", log_level="WARNING")
store = Store()


@mcp.tool()
def list_equipment(identity: str) -> list[dict]:
    """Équipements que l'utilisateur a le droit de voir."""
    return store.list_equipment(identity)


@mcp.tool()
def get_equipment_history(identity: str, equipment_id: str, limit: int = 5) -> list[dict]:
    """Dernières interventions sur un équipement (les plus récentes d'abord)."""
    return store.get_equipment_history(identity, equipment_id, limit)


@mcp.tool()
def get_open_tickets(identity: str, equipment_id: str) -> list[dict]:
    """Tickets encore ouverts pour un équipement."""
    return store.get_open_tickets(identity, equipment_id)


@mcp.tool()
def create_ticket(identity: str, equipment_id: str, title: str, description: str,
                  priority: str, approval_token: str) -> dict:
    """Crée un ticket. Exige un jeton d'approbation valide pour ce contenu exact."""
    return store.create_ticket(identity, equipment_id, title, description, priority,
                               approval_token)


if __name__ == "__main__":
    mcp.run()
