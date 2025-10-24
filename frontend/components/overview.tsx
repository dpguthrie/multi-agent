import { motion } from "framer-motion";

interface OverviewProps {
  onSuggestionClick?: (text: string) => void;
}

export const Overview = ({ onSuggestionClick }: OverviewProps) => {
  const suggestions = [
    { icon: "📊", title: "Sales & Analytics", text: "What were my total sales last month?" },
    { icon: "🍕", title: "Menu & Items", text: "What are my best selling items?" },
    { icon: "💰", title: "Pricing", text: "How do I update my menu prices?" },
    { icon: "❓", title: "Help & Support", text: "How do I manage my restaurant hours?" },
  ];

  return (
    <motion.div
      key="overview"
      className="max-w-3xl mx-auto md:mt-20"
      initial={{ opacity: 0, scale: 0.98 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.98 }}
      transition={{ delay: 0.5 }}
    >
      <div className="rounded-xl p-6 flex flex-col gap-8 leading-relaxed text-center max-w-xl">
        <div className="flex flex-col items-center gap-4">
          <div className="flex items-center gap-3">
            <svg aria-hidden="true" width="64" height="36" viewBox="0 0 99.5 56.5" fill="#FF3008">
              <path d="M95.64,13.38A25.24,25.24,0,0,0,73.27,0H2.43A2.44,2.44,0,0,0,.72,4.16L16.15,19.68a7.26,7.26,0,0,0,5.15,2.14H71.24a6.44,6.44,0,1,1,.13,12.88H36.94a2.44,2.44,0,0,0-1.72,4.16L50.66,54.39a7.25,7.25,0,0,0,5.15,2.14H71.38c20.26,0,35.58-21.66,24.26-43.16"></path>
            </svg>
            <span className="text-4xl font-bold text-[#FF3008]">DOORDASH</span>
          </div>
        </div>
        <h1 className="text-2xl font-semibold tracking-tight">
          Merchant Assistant
        </h1>
        <p className="text-lg text-muted-foreground">
          Get instant answers about your restaurant's performance, menu, orders, and more.
          Powered by AI agents with real-time access to your data.
        </p>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">
          {suggestions.map((suggestion, index) => (
            <button
              key={index}
              onClick={() => onSuggestionClick?.(suggestion.text)}
              className="rounded-lg border border-border bg-background p-4 text-left hover:bg-accent transition-colors"
            >
              <div className="font-medium mb-1">{suggestion.icon} {suggestion.title}</div>
              <div className="text-sm text-muted-foreground">{suggestion.text}</div>
            </button>
          ))}
        </div>
      </div>
    </motion.div>
  );
};
