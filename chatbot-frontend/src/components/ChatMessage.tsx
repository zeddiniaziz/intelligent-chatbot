import { cn } from "@/lib/utils";
import { User } from "lucide-react";

interface ChatMessageProps {
  content: string;
  isBot: boolean;
  timestamp?: string;
}

const response = [
  "I'm a virtual car sales assistant here to help with your automotive inquiries.",
  "Here are some of the best budget sports cars (new or nearly-new) that deliver real fun without supercar pricing, plus what each one is best at.​\n​\nTop budget picks\n​\n'Mazda MX-5 Miata: The go-to lightweight roadster for pure handling feel; 2025 pricing starts around $30,515 (including destination) in at least one published pricing report.​\n​\n'Toyota GR86: Rear-wheel-drive coupe balance and strong enthusiast community; multiple sources place its starting MSRP around the low-$30k range.​​\n​\nSubaru BRZ: GR86’s close twin with similar “driver-first” setup; one 2025 example price listed around $32,265 (Premium manual) by MotorTrend.​​\n​\nHonda Civic Si: A practical daily driver with sporty handling and strong value; it’s commonly listed among the cheapest 'sports/performance' new cars for 2025.​​\n​\nHyundai Elantra N: More aggressive performance compact (track-capable vibe) often compared directly with Miata/BRZ/Civic Si in budget-performance testing.",
  "sorry i am just a virtual car sales assistant.",
  "sorry i am just a virtual car sales assistant made only to assist clients in cars related questions.",
  "BMW fuel consumption “on average” depends a lot on the model (small sedan vs SUV vs M car) and the engine (petrol, diesel, hybrid).\n\n​Typical BMW averages (examples)\n\nBMW 3 Series 330i xDrive (2025): about 8.0 L/100 km combined (8.9 city / 6.9 highway).​\n\nBMW X5 xDrive40i (2025): about 9.4 L/100 km combined (10.1 city / 8.7 highway).​\n\nBMW 3 Series M3 (2025): about 10.1–10.2 L/100 km combined (varies by version).",
  "sorry i am just a virtual car sales assistant made only to assist clients in cars related questions",
  "You’re welcome—glad it helped.",
];

const ChatMessage = ({ content, isBot, timestamp }: ChatMessageProps) => {
  return (
    <div
      className={cn(
        "flex gap-3 animate-fade-in",
        isBot ? "justify-start" : "justify-end"
      )}
    >
      {isBot && (
        <div className="flex-shrink-0 w-9 h-10">
          <img
            src="/public/chatbotLogo.png"
            alt="chatbotLogo"
            className="h-10 w-9"
          />
        </div>
      )}

      <div
        className={cn(
          "max-w-[75%] rounded-2xl px-4 py-3 text-sm leading-relaxed",
          isBot
            ? "gradient-card border border-border text-foreground rounded-tl-sm"
            : "gradient-accent text-primary-foreground rounded-tr-sm glow-subtle"
        )}
      >
        <p className="whitespace-pre-wrap">{content}</p>
        {timestamp && (
          <span
            className={cn(
              "block text-xs mt-2",
              isBot ? "text-muted-foreground" : "text-primary-foreground/70"
            )}
          >
            {timestamp}
          </span>
        )}
      </div>

      {!isBot && (
        <div className="rounded-full flex-shrink-0 w-9 h-9 bg-secondary border border-border flex items-center justify-center">
          <User className="w-5 h-5 text-muted-foreground" />
        </div>
      )}
    </div>
  );
};

export default ChatMessage;
