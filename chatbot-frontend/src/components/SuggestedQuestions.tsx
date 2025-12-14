import { Zap, Gauge, Wrench, Euro } from "lucide-react";

interface SuggestedQuestionsProps {
  onSelect: (question: string) => void;
}

const suggestions = [
  {
    icon: Zap,
    text: "Best electric cars in 2024?",
  },
  {
    icon: Gauge,
    text: "Compare BMW M3 vs Audi RS5",
  },
  {
    icon: Wrench,
    text: "Common maintenance tips",
  },
  {
    icon: Euro,
    text: "Best budget sports cars",
  },
];

const SuggestedQuestions = ({ onSelect }: SuggestedQuestionsProps) => {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 max-w-2xl mx-auto px-4">
      {suggestions.map((suggestion, index) => (
        <button
          key={index}
          onClick={() => onSelect(suggestion.text)}
          className="flex items-center gap-3 px-4 py-3 gradient-card border border-border rounded-full text-left text-sm text-foreground hover:border-primary/50 hover:glow-subtle transition-all group"
        >
          <suggestion.icon className="w-5 h-5 text-primary group-hover:scale-110 transition-transform" />
          <span>{suggestion.text}</span>
        </button>
      ))}
    </div>
  );
};

export default SuggestedQuestions;
