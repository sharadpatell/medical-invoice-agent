# Tool to validate extracted medicines against local warehouse database
# Uses ChromaDB semantic search to find medicine matches
# Also does exact match against Excel DB for stock quantity check
# Returns: in_stock, out_of_stock lists with details

import pandas as pd
from tools.base_tool import BaseTool
from services.vector_store_service import get_medicine_vectorstore
from utils.logger import get_logger

logger = get_logger(__name__)

class ValidationTool(BaseTool):
    name = "validation_tool"
    description = "Validates extracted medicines against warehouse database and checks stock"

    def __init__(self):
        # Load Excel DB for exact stock quantity check
        # Load vector store for semantic medicine name matching
        self.df = pd.read_excel("data/documents/medicine_db.xlsx")
        self.vectorstore = get_medicine_vectorstore()

    def _semantic_search(self, medicine_name: str) -> dict:
        # Semantic search handles spelling variations and partial names
        # e.g. "Paracetamol" matches "Paracetamol 500mg"
        results = self.vectorstore.similarity_search_with_score(medicine_name, k=1)
        if results:
            doc, score = results[0]
            if score < 0.5:
                return doc.metadata
        return None

    def _check_stock(self, medicine_name: str) -> dict:
        # Exact match in Excel DB for accurate stock quantity
        match = self.df[
            self.df["medicine_name"].str.lower() == medicine_name.lower()
        ]
        if not match.empty:
            row = match.iloc[0]
            return {
                "medicine_name": row["medicine_name"],
                "quantity": int(row["quantity"]),
                "price": float(row["price"]),
                "supplier": row["supplier"],
                "supplier_contact": row["supplier_contact"]
            }
        return None

    def run(self, medicines: list) -> dict:
        # Process each extracted medicine
        # Classify into in_stock or out_of_stock
        in_stock = []
        out_of_stock = []

        for medicine in medicines:
            name = medicine.get("medicine_name", "")
            required_qty = medicine.get("quantity", 0)

            # First try exact match, fallback to semantic search
            db_result = self._check_stock(name)
            if not db_result:
                db_result = self._semantic_search(name)

            if db_result:
                if db_result["quantity"] >= required_qty:
                    # Medicine available in sufficient quantity
                    in_stock.append({**medicine, **db_result, "status": "in_stock"})
                else:
                    # Medicine found but insufficient quantity
                    out_of_stock.append({**medicine, **db_result, "status": "out_of_stock"})
            else:
                # Medicine not found in database at all
                out_of_stock.append({**medicine, "status": "not_found"})

        logger.info(f"Validation: {len(in_stock)} in stock, {len(out_of_stock)} out of stock")
        return {"in_stock": in_stock, "out_of_stock": out_of_stock}