"use client";

import { ChangeEvent, FormEvent, useEffect, useMemo, useRef, useState } from "react";

import { AssistantTips } from "../components/chat/assistant-tips";
import { ChatComposer } from "../components/chat/chat-composer";
import { MessageBubble } from "../components/chat/message-bubble";
import { ResultPanel } from "../components/chat/result-panel";
import { ChatMessage } from "../components/chat/types";
import { ChatContext, ChatResponseMeta, ProductCardItem, sendChatMessage } from "../lib/api";

const starterPrompts = [
  "Recommend me a t-shirt for sports",
  "Show me running shoes under $100",
  "I need a backpack for college",
  "What can you do?",
];

const initialMessages: ChatMessage[] = [
  {
    id: "assistant-welcome",
    role: "assistant",
    text: "Hi — I’m your commerce assistant. I can answer shopping questions, recommend products from the catalog, and find visually similar items from an uploaded image.",
    responseType: "chat",
  },
];

type LatestAssistantResult = {
  products: ProductCardItem[];
  meta: ChatResponseMeta | null;
};

export default function Home() {
  const [messages, setMessages] = useState<ChatMessage[]>(initialMessages);
  const [inputValue, setInputValue] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [selectedFilePreviewUrl, setSelectedFilePreviewUrl] = useState<string | null>(null);
  const [chatContext, setChatContext] = useState<ChatContext | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [errorText, setErrorText] = useState<string | null>(null);

  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const messagesEndRef = useRef<HTMLDivElement | null>(null);

  const latestAssistantResult = useMemo<LatestAssistantResult>(() => {
    const reversed = [...messages].reverse();
    const latestAssistantMessageWithProducts = reversed.find(
      (message) =>
        message.role === "assistant" &&
        message.products !== undefined &&
        message.products.length > 0,
    );

    return {
      products: latestAssistantMessageWithProducts?.products ?? [],
      meta: latestAssistantMessageWithProducts?.meta ?? null,
    };
  }, [messages]);

  const hasOnlyWelcomeMessage =
    messages.length === 1 &&
    messages[0]?.role === "assistant" &&
    messages[0]?.id === "assistant-welcome";

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const trimmed = inputValue.trim();
    if (!trimmed && !selectedFile) {
      return;
    }

    setErrorText(null);
    setIsLoading(true);

    const uploadedFile = selectedFile;
    const uploadedPreviewUrl = selectedFilePreviewUrl;

    const userText = trimmed || "Find something like this image";

    const userMessage: ChatMessage = {
      id: `user-${Date.now()}`,
      role: "user",
      text: userText,
      uploadedImagePreviewUrl: uploadedPreviewUrl,
    };

    setMessages((currentMessages) => [...currentMessages, userMessage]);

    setInputValue("");
    setSelectedFile(null);
    setSelectedFilePreviewUrl(null);

    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }

    try {
      const response = await sendChatMessage({
        message: trimmed,
        context: chatContext,
        image: uploadedFile,
      });

      const assistantMessage: ChatMessage = {
        id: `assistant-${Date.now() + 1}`,
        role: "assistant",
        text: response.message,
        products: response.products ?? [],
        responseType: response.response_type,
        meta: response.meta ?? null,
      };

      setMessages((currentMessages) => [...currentMessages, assistantMessage]);
      setChatContext(response.context ?? null);
    } catch (error) {
      const message =
        error instanceof Error
          ? error.message
          : "Something went wrong while contacting the commerce assistant.";

      setErrorText(message);

      setMessages((currentMessages) => [
        ...currentMessages,
        {
          id: `assistant-error-${Date.now() + 2}`,
          role: "assistant",
          text: message,
          responseType: "error",
          meta: {
            mode: "error",
            title: "Frontend request error",
            category: null,
            applied_filters: [],
            result_count: 0,
            source_type: null,
            fallback_used: false,
            fallback_reason: message,
            based_on_previous_results: false,
          },
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  }

  function handlePromptClick(prompt: string) {
    setInputValue(prompt);
  }

  function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0] ?? null;
    setSelectedFile(file);

    if (!file) {
      setSelectedFilePreviewUrl(null);
      return;
    }

    const objectUrl = URL.createObjectURL(file);
    setSelectedFilePreviewUrl(objectUrl);
  }

  function handleRemoveSelectedImage() {
    setSelectedFile(null);
    setSelectedFilePreviewUrl(null);

    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  }

  return (
    <main className="min-h-screen bg-slate-950 text-slate-100">
      <div className="mx-auto flex min-h-screen max-w-7xl flex-col px-4 py-6 md:px-6 lg:px-8">
        <header className="mb-6 rounded-3xl border border-slate-800 bg-slate-900/80 p-6 shadow-2xl shadow-black/20">
          <div className="flex flex-col gap-3 lg:flex-row lg:items-end lg:justify-between">
            <div>
              <p className="text-sm font-medium uppercase tracking-[0.2em] text-cyan-400">
                Commerce AI Agent
              </p>
              <h1 className="mt-2 text-3xl font-semibold tracking-tight text-white">
                Unified shopping assistant
              </h1>
              <p className="mt-3 max-w-3xl text-sm leading-6 text-slate-300">
                Ask for recommendations, refine results across turns, or upload an image to find
                visually similar products from the catalog.
              </p>
            </div>

            <div className="grid gap-2 sm:grid-cols-2">
              {starterPrompts.map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  onClick={() => handlePromptClick(prompt)}
                  className="rounded-2xl border border-slate-700 bg-slate-800 px-4 py-3 text-left text-sm text-slate-200 transition hover:border-cyan-400 hover:bg-slate-800/80"
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>
        </header>

        <section className="grid flex-1 gap-6 lg:grid-cols-[1.2fr_0.8fr]">
          <div className="flex min-h-[600px] flex-col rounded-3xl border border-slate-800 bg-slate-900/80 shadow-2xl shadow-black/20">
            <div className="border-b border-slate-800 px-5 py-4">
              <h2 className="text-lg font-semibold text-white">Assistant conversation</h2>
              <p className="mt-1 text-sm text-slate-400">
                Multi-turn chat-first interface for recommendations, refinement, and image search.
              </p>
            </div>

            <div className="flex-1 space-y-4 overflow-y-auto px-5 py-5">
              {hasOnlyWelcomeMessage ? <AssistantTips onTipClick={handlePromptClick} /> : null}

              {messages.map((message) => (
                <MessageBubble key={message.id} message={message} />
              ))}

              {isLoading ? (
                <div className="max-w-3xl rounded-2xl border border-slate-800 bg-slate-950/60 px-4 py-3">
                  <p className="mb-2 text-xs font-semibold uppercase tracking-[0.18em] text-slate-400">
                    Assistant
                  </p>
                  <p className="text-sm leading-6 text-slate-300">
                    Thinking through your request and checking the catalog...
                  </p>
                </div>
              ) : null}

              <div ref={messagesEndRef} />
            </div>

            <ChatComposer
              inputValue={inputValue}
              isLoading={isLoading}
              errorText={errorText}
              selectedFile={selectedFile}
              selectedFilePreviewUrl={selectedFilePreviewUrl}
              fileInputRef={fileInputRef}
              onInputChange={setInputValue}
              onFileChange={handleFileChange}
              onRemoveSelectedImage={handleRemoveSelectedImage}
              onSubmit={handleSubmit}
            />
          </div>

          <ResultPanel
            products={latestAssistantResult.products}
            meta={latestAssistantResult.meta}
          />
        </section>
      </div>
    </main>
  );
}