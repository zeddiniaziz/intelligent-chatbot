"""
Enhanced Chatbot Application
Main entry point for the automotive FAQ chatbot with intelligent LLM fallback.
"""

from src.victBot import Chatbot

def main():
    """Run the chatbot in interactive mode."""
    print("=" * 60)
    print("Enhanced Automotive Chatbot")
    print("=" * 60)
    print("\nInitializing chatbot (this may take a moment)...")
    
    # Initialize chatbot with default config
    # You can customize thresholds here or they will use config.py defaults
    bot = Chatbot()
    
    print("\n✓ Chatbot ready!")
    print("\nAsk me anything about cars, automotive services, or maintenance.")
    print("Type 'quit' to exit, 'verbose' to toggle detailed mode.\n")
    
    verbose = False
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == "quit":
                print("\nGoodbye!")
                break
            
            if user_input.lower() == "verbose":
                verbose = not verbose
                print(f"\n[Verbose mode: {'ON' if verbose else 'OFF'}]\n")
                continue
            
            # Get response (with optional verbose logging)
            response = bot.get_response(user_input, verbose=verbose)
            
            if not verbose:
                print(f"Bot: {response}\n")
        
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\n[Error] {e}\n")
            print("Please try again or type 'quit' to exit.\n")


if __name__ == "__main__":
    main()
