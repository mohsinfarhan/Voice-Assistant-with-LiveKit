import asyncio
import sys
import logging
import signal
from dotenv import load_dotenv

# Ensure environment variables are loaded before imports that use them
load_dotenv()

from agent import VoiceAgent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("main")

async def main():
    """
    Initializes and runs the voice agent with proper lifecycle management.
    """
    logger.info("Starting voice agent...")
    
    agent = VoiceAgent()
    room_name = "playground-iObk-oaur"

    try:
        logger.info(f"Connecting to room: {room_name}...")
        await agent.connect(room_name)
        logger.info("Agent connected. Listening for audio...")

        # Maintain the connection until a cancellation signal is received
        await agent.listen()
        
    except asyncio.CancelledError:
        logger.info("Main task cancelled, initiating shutdown...")
    except Exception as e:
        logger.error(f"Unexpected error in main loop: {e}")
    finally:
        logger.info("Cleaning up agent resources...")
        # Add agent.disconnect() here if you implement it in agent.py

if __name__ == "__main__":
    # Windows specific event loop policy for LiveKit/FFI compatibility
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    # Handle OS signals for graceful termination (non-Windows)
    if sys.platform != "win32":
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, lambda: asyncio.create_task(loop.stop()))

    try:
        loop.run_until_complete(main())
    except KeyboardInterrupt:
        logger.info("KeyboardInterrupt received.")
    finally:
        logger.info("Shutting down event loop and pending tasks...")
        
        # 1. Capture all pending tasks
        pending = asyncio.all_tasks(loop)
        
        # 2. Cancel all tasks
        for task in pending:
            task.cancel()
        
        # 3. Allow tasks a brief window to cancel gracefully
        if pending:
            loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))
            
        # 4. Final loop closure
        loop.run_until_complete(loop.shutdown_asyncgens())
        loop.close()
        
        logger.info("Voice agent shutdown complete.")