# MCP (Model Context Protocol) implementation
# Handles two MCP tools:
#   1. Filesystem Read — reads invoice files from data/invoices/
#   2. Filesystem Write — writes order JSON to data/orders/
# MCP makes tool calls standardized and observable across agents

import os
import json
from datetime import datetime
from protocols.base_protocol import BaseProtocol
from utils.logger import get_logger
import yaml

logger = get_logger(__name__)

def load_protocol_config():
    with open("configs/protocol_config.yaml", "r") as f:
        return yaml.safe_load(f)

class MCPFilesystemProtocol(BaseProtocol):
    name = "mcp_filesystem"

    def __init__(self):
        # Load paths from protocol config
        config = load_protocol_config()
        self.invoices_path = config["mcp"]["filesystem"]["invoices_path"]
        self.orders_path = config["mcp"]["filesystem"]["orders_path"]
        os.makedirs(self.invoices_path, exist_ok=True)
        os.makedirs(self.orders_path, exist_ok=True)

    def send(self, data: dict) -> dict:
        # MCP Tool 2: Write order record to filesystem as JSON
        # Called by Order/Voice Agent after processing is complete
        self.log_communication("WRITE", data)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"order_{timestamp}.json"
        filepath = os.path.join(self.orders_path, filename)

        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)

        logger.info(f"MCP Write: Order saved to {filepath}")
        return {"status": "success", "file": filepath}

    def receive(self, filename: str = None) -> dict:
        # MCP Tool 1: Read invoice file from filesystem
        # Called by Extraction Agent to get invoice content
        data = {"filename": filename or ""}
        self.log_communication("READ", data)

        if filename:
            filepath = os.path.join(self.invoices_path, filename)
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"Invoice not found: {filepath}")
            logger.info(f"MCP Read: Invoice loaded from {filepath}")
            return {"status": "success", "filepath": filepath}

        # If no filename, list all available invoices
        files = os.listdir(self.invoices_path)
        logger.info(f"MCP Read: Found {len(files)} invoices")
        return {"status": "success", "files": files}

    def write_order(self, order_data: dict) -> dict:
        # Convenience method for writing final order
        return self.send(order_data)

    def read_invoice(self, filename: str) -> dict:
        # Convenience method for reading invoice file
        return self.receive(filename)