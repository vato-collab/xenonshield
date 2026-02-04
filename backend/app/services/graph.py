from typing import Dict, List

from sqlalchemy.orm import Session

from ..models.event import Event


def build_graph(db: Session, tenant_id: str, limit: int = 300) -> Dict:
    events: List[Event] = (
        db.query(Event)
        .filter(Event.tenant_id == tenant_id)
        .order_by(Event.occurred_at.desc())
        .limit(limit)
        .all()
    )

    nodes = {}
    edges = {}

    def add_node(node_id: str, node_type: str):
        if node_id not in nodes:
            nodes[node_id] = {"id": node_id, "type": node_type, "count": 1}
        else:
            nodes[node_id]["count"] += 1

    def add_edge(source: str, target: str, edge_type: str):
        key = (source, target, edge_type)
        if key not in edges:
            edges[key] = {"source": source, "target": target, "type": edge_type, "weight": 1}
        else:
            edges[key]["weight"] += 1

    for event in events:
        account = f"acct:{event.account_id}"
        add_node(account, "account")

        if event.device_id:
            device = f"device:{event.device_id}"
            add_node(device, "device")
            add_edge(account, device, "uses_device")

        if event.ip_address:
            ip = f"ip:{event.ip_address}"
            add_node(ip, "ip")
            add_edge(account, ip, "uses_ip")

        if event.merchant_id:
            merchant = f"merchant:{event.merchant_id}"
            add_node(merchant, "merchant")
            add_edge(account, merchant, "pays_merchant")

    return {"nodes": list(nodes.values()), "edges": list(edges.values())}
