# # Voice Agent — Final agent in the pipeline
# # Converts order summary into speech using pyttsx3 (offline, free)
# # Informs pharmacist/user about order status hands-free
# # Also generates text summary for Streamlit UI display
# # Triggered by Supervisor after Order Agent completes

# from agents.base_agent import BaseAgent
# from utils.logger import get_logger
# import pyttsx3

# logger = get_logger(__name__)

# class VoiceAgent(BaseAgent):
#     name = "voice_agent"
#     description = "Converts final order summary to voice and informs user about order status"

#     def __init__(self):
#         # Initialize pyttsx3 offline TTS engine
#         # No API key needed — fully local and free
#         self.engine = pyttsx3.init()
#         self.engine.setProperty("rate", 150)
#         self.engine.setProperty("volume", 1.0)

#     def _build_summary_text(self, state: dict) -> str:
#         # Build natural language summary from order record
#         # This is what gets spoken aloud to the user
#         order = state.get("order_record", {})

#         total_in_stock = order.get("total_in_stock", 0)
#         total_out_of_stock = order.get("total_out_of_stock", 0)
#         order_id = order.get("order_id", "unknown")

#         warehouse_orders = order.get("warehouse_orders", [])
#         vendor_orders = order.get("vendor_orders", [])

#         # Build spoken summary line by line
#         lines = []
#         lines.append(f"Order {order_id} has been processed.")
#         lines.append(f"{total_in_stock} medicines are available in warehouse and orders have been confirmed.")

#         # Mention each warehouse medicine
#         for item in warehouse_orders:
#             lines.append(
#                 f"{item['medicine_name']}, quantity {item['quantity']}, "
#                 f"ordered from {item['supplier']}."
#             )

#         if total_out_of_stock > 0:
#             lines.append(
#                 f"{total_out_of_stock} medicines are out of stock. "
#                 f"External vendors have been identified."
#             )
#             # Mention each out of stock medicine
#             for item in vendor_orders:
#                 vendors = item.get("suggested_vendors", [])
#                 vendor_name = vendors[0].get("vendor_name", "unknown vendor") if vendors else "no vendor found"
#                 lines.append(
#                     f"{item['medicine_name']} is out of stock. "
#                     f"Suggested vendor: {vendor_name}."
#                 )

#         lines.append("Please review the order details on your screen.")
#         return " ".join(lines)

#     def _speak(self, text: str):
#         # Convert text to speech using pyttsx3
#         # Runs synchronously — waits until speech is complete
#         try:
#             self.engine.say(text)
#             self.engine.runAndWait()
#             logger.info("Voice Agent: speech completed")
#         except Exception as e:
#             # Voice failure should not stop the pipeline
#             logger.warning(f"Voice Agent: speech failed: {e}")

#     def execute(self, state: dict) -> dict:
#         # Guardrail: order must be placed before voice summary
#         if state.get("order_status") != "success":
#             raise ValueError("Order not complete, cannot generate voice summary")

#         logger.info("Voice Agent: generating order summary")

#         # Build natural language summary
#         summary_text = self._build_summary_text(state)

#         # Speak summary aloud to user
#         logger.info("Voice Agent: speaking order summary")
#         self._speak(summary_text)

#         # Store summary in state for Streamlit UI display
#         state["voice_summary"] = summary_text
#         state["voice_status"] = "success"

#         logger.info("Voice Agent: completed successfully")
#         return state



# Voice Agent using edge-tts for clear natural speech
# Free Microsoft Edge TTS — much better quality than pyttsx3
# Saves audio file then plays it

from agents.base_agent import BaseAgent
from utils.logger import get_logger
import edge_tts
import asyncio
import os

logger = get_logger(__name__)

class VoiceAgent(BaseAgent):
    name = "voice_agent"
    description = "Converts final order summary to voice using edge-tts"

    def __init__(self):
        # Use Microsoft Aria — clear natural English voice
        self.voice = "en-US-AriaNeural"
        self.output_file = "data/orders/voice_summary.mp3"

    async def _speak_async(self, text: str):
        # Generate speech and save as mp3
        communicate = edge_tts.Communicate(text, self.voice)
        await communicate.save(self.output_file)

    # def _speak(self, text: str):
    #     # Run async speech generation
    #     asyncio.run(self._speak_async(text))
    #     # Play the audio file
    #     os.system(f"start {self.output_file}")
    #     logger.info("Voice Agent: speech completed")
    
    def _speak(self, text: str):
    # Generate speech and play using pygame — no media player popup
        asyncio.run(self._speak_async(text))
        
        try:
            import pygame
            pygame.mixer.init()
            pygame.mixer.music.load(self.output_file)
            pygame.mixer.music.play()
            # Wait until speech finishes
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
            pygame.mixer.quit()
        except Exception as e:
            logger.warning(f"pygame playback failed, trying os: {e}")
            os.system(f"start {self.output_file}")
        
        logger.info("Voice Agent: speech completed")

    def _build_summary_text(self, state: dict) -> str:
        order = state.get("order_record", {})
        total_in_stock = order.get("total_in_stock", 0)
        total_out_of_stock = order.get("total_out_of_stock", 0)
        order_id = order.get("order_id", "unknown")
        warehouse_orders = order.get("warehouse_orders", [])
        vendor_orders = order.get("vendor_orders", [])

        lines = []
        lines.append(f"Order {order_id} has been processed.")
        lines.append(f"{total_in_stock} medicines are available in warehouse and orders have been confirmed.")

        for item in warehouse_orders:
            lines.append(
                f"{item['medicine_name']}, quantity {item['quantity']}, "
                f"ordered from {item['supplier']}."
            )

        if total_out_of_stock > 0:
            lines.append(f"{total_out_of_stock} medicines are out of stock. External vendors have been identified.")
            for item in vendor_orders:
                vendors = item.get("suggested_vendors", [])
                vendor_name = vendors[0].get("vendor_name", "unknown vendor") if vendors else "no vendor found"
                lines.append(f"{item['medicine_name']} is out of stock. Suggested vendor: {vendor_name}.")

        lines.append("Please review the order details on your screen.")
        return " ".join(lines)

    def execute(self, state: dict) -> dict:
        if state.get("order_status") != "success":
            raise ValueError("Order not complete, cannot generate voice summary")

        logger.info("Voice Agent: generating order summary")
        summary_text = self._build_summary_text(state)

        logger.info("Voice Agent: speaking order summary")
        self._speak(summary_text)

        state["voice_summary"] = summary_text
        state["voice_status"] = "success"
        logger.info("Voice Agent: completed successfully")
        return state