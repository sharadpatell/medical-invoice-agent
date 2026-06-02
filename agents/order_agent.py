# Order Agent — Sequential agent after Validation + Web Research
# Processes both in_stock and out_of_stock medicines
# For in_stock: places order directly from warehouse
# For out_of_stock: places order via external vendor found by Web Research Agent
# Uses MCP Filesystem Protocol to write order JSON to disk
# This is MCP Tool 2 in action — standardized file write via protocol

from agents.base_agent import BaseAgent
from protocols.mcp_protocol import MCPFilesystemProtocol
from utils.logger import get_logger
from datetime import datetime

logger = get_logger(__name__)

class OrderAgent(BaseAgent):
    name = "order_agent"
    description = "Places orders for in_stock medicines from warehouse and out_of_stock from vendors"

    def __init__(self):
        # Initialize MCP filesystem protocol for writing order records
        self.mcp = MCPFilesystemProtocol()

    def _create_order_record(self, state: dict) -> dict:
        # Build complete order record from validated medicines
        # and vendor results for out of stock items
        in_stock = state.get("in_stock_medicines", [])
        out_of_stock = state.get("out_of_stock_medicines", [])
        vendor_results = state.get("vendor_results", [])

        # Map vendor results by medicine name for quick lookup
        vendor_map = {
            v["medicine_name"]: v.get("vendors", [])
            for v in vendor_results
        }

        # Build warehouse orders for in_stock medicines
        warehouse_orders = []
        for medicine in in_stock:
            warehouse_orders.append({
                "medicine_name": medicine["medicine_name"],
                "quantity": medicine.get("quantity", 0),
                "price": medicine.get("price", 0),
                "supplier": medicine.get("supplier", "warehouse"),
                "order_type": "warehouse",
                "status": "confirmed"
            })

        # Build vendor orders for out_of_stock medicines
        vendor_orders = []
        for medicine in out_of_stock:
            name = medicine["medicine_name"]
            vendors = vendor_map.get(name, [])
            vendor_orders.append({
                "medicine_name": name,
                "quantity": medicine.get("quantity", 0),
                "suggested_vendors": vendors[:2],
                "order_type": "external_vendor",
                "status": "pending_confirmation"
            })

        # Complete order record with timestamp
        order_record = {
            "order_id": f"ORD_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "created_at": datetime.now().isoformat(),
            "invoice_file": state.get("invoice_filename", ""),
            "warehouse_orders": warehouse_orders,
            "vendor_orders": vendor_orders,
            "total_in_stock": len(warehouse_orders),
            "total_out_of_stock": len(vendor_orders),
            "order_status": "processed"
        }

        return order_record

    def execute(self, state: dict) -> dict:
        # Guardrail: validation must be complete before placing orders
        if state.get("validation_status") != "success":
            raise ValueError("Validation not complete, cannot place orders")

        logger.info("Order Agent: building order record")

        # Create complete order record
        order_record = self._create_order_record(state)

        # MCP Tool 2: Write order to filesystem via MCP protocol
        logger.info("MCP Write: saving order record via filesystem protocol")
        mcp_result = self.mcp.write_order(order_record)

        if mcp_result["status"] != "success":
            raise ValueError("MCP failed to write order record")

        # Update state with order details
        state["order_record"] = order_record
        state["order_file"] = mcp_result["file"]
        state["order_status"] = "success"

        logger.info(f"Order Agent: order {order_record['order_id']} placed successfully")
        return state