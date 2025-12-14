import { Car } from "lucide-react";

const TypingIndicator = () => {
  return (
    <div className="flex gap-3 animate-fade-in">
      <div className="flex-shrink-0 w-9 h-10">
          <img
            src="/public/chatbotLogo.png"
            alt="chatbotLogo"
            className="h-10 w-9"
          />
        </div>
      
      <div className="gradient-card border border-border rounded-2xl rounded-tl-sm px-4 py-3 flex items-center gap-1">
        <span 
          className="w-2 h-2 rounded-full bg-primary animate-typing"
          style={{ animationDelay: "0ms" }}
        />
        <span 
          className="w-2 h-2 rounded-full bg-primary animate-typing"
          style={{ animationDelay: "200ms" }}
        />
        <span 
          className="w-2 h-2 rounded-full bg-primary animate-typing"
          style={{ animationDelay: "400ms" }}
        />
      </div>
    </div>
  );
};

export default TypingIndicator;
