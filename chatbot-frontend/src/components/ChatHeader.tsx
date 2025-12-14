import { Car } from "lucide-react";
import { Link } from "react-router-dom";

const ChatHeader = () => {
  return (
    <header className="flex items-center gap-4 px-6 py-4 border-b border-border gradient-card">
      <div className="flex items-center justify-center w-15 h-15">
        <Link to="/" className="flex items-center gap-2">
            <img
              src="/public/chatbotLogo.png"
              alt="VetCare"
              className="h-14 w-12"
            />
        </Link>
      </div>
      <div className="flex flex-col">
        <h1 className="text-xl font-semibold text-foreground tracking-tight">
          AutoBot
        </h1>
        <p className="text-sm text-muted-foreground">Your AI Car Expert</p>
      </div>
      <div className="ml-auto flex items-center gap-2">
        <span className="flex items-center gap-2 text-sm text-muted-foreground">
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
          Online
        </span>
      </div>
    </header>
  );
};

export default ChatHeader;
