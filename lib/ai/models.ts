// Curated list of top models from Vercel AI Gateway
export const DEFAULT_CHAT_MODEL = "openai/gpt-5-mini";

export type ChatModel = {
  id: string;
  name: string;
  provider: string;
  description: string;
  supportsReasoning: boolean;
};

export const chatModels: ChatModel[] = [
  // OpenAI
  {
    id: "openai/gpt-5-mini",
    name: "GPT-5 Mini",
    provider: "openai",
    description: "Most capable OpenAI model",
    supportsReasoning: true,
  },
  // Google
  {
    id: "google/gemini-3-pro-preview",
    name: "Gemini 3 Pro",
    provider: "google",
    description: "Most capable Google model",
    supportsReasoning: true,
  },
  // Anthropic (Reasoning)
  {
    id: "anthropic/claude-3.7-sonnet-thinking",
    name: "Claude 3.7 Sonnet",
    provider: "anthropic",
    description: "Extended thinking for complex problems",
    supportsReasoning: true,
  },
  // Aliyun (Qwen)
  {
    id: "alibaba/qwen-max",
    name: "Qwen Max",
    provider: "alibaba",
    description: "Most capable Qwen model",
    supportsReasoning: false,
  },
  {
    id: "alibaba/qwen-plus",
    name: "Qwen Plus",
    provider: "alibaba",
    description: "Fast and capable Qwen model",
    supportsReasoning: false,
  },
];

// Group models by provider for UI
export const allowedModelIds = new Set(chatModels.map((m) => m.id));

export const modelsByProvider = chatModels.reduce(
  (acc, model) => {
    if (!acc[model.provider]) {
      acc[model.provider] = [];
    }
    acc[model.provider].push(model);
    return acc;
  },
  {} as Record<string, ChatModel[]>
);
