"use client";

import { useEffect, useRef, useState } from "react";
import { LoadingSkeleton } from "@/components/LoadingSkeleton";
import { Bot, Send, Plus, PanelLeftClose, PanelLeft, Trash2, MessageCircle } from "lucide-react";

type ChatMessage = {
  id: number;
  session_id: number;
  role: string;
  content: string;
  intent: string | null;
  created_at: string;
};

type ChatSession = {
  id: number;
  user_id: number;
  title: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string | null;
};

type BotResponse = {
  session_id: number;
  user_message: ChatMessage;
  bot_response: ChatMessage;
};

export default function ChatbotPage() {
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [activeSessionId, setActiveSessionId] = useState<number | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [loading, setLoading] = useState(true);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const fetchSessions = async () => {
    try {
      const res = await fetch("/api/chatbot/sessions", { credentials: "include" });
      if (res.ok) setSessions(await res.json());
    } catch (err) {
      console.error("Failed to fetch sessions:", err);
    }
  };

  const fetchSessionMessages = async (sessionId: number) => {
    try {
      const res = await fetch(`/api/chatbot/sessions/${sessionId}`, { credentials: "include" });
      if (res.ok) {
        const data = await res.json();
        setMessages(data.messages || []);
        setActiveSessionId(sessionId);
      }
    } catch (err) {
      console.error("Failed to fetch messages:", err);
    }
  };

  useEffect(() => {
    const init = async () => {
      setLoading(true);
      await fetchSessions();
      setLoading(false);
    };
    init();
  }, []);

  const handleSend = async () => {
    if (!input.trim() || sending) return;

    const userText = input.trim();
    setInput("");
    setSending(true);

    // Optimistically add user message
    const tempUserMsg: ChatMessage = {
      id: Date.now(),
      session_id: activeSessionId || 0,
      role: "user",
      content: userText,
      intent: null,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUserMsg]);

    try {
      const res = await fetch("/api/chatbot/message", {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: userText,
          session_id: activeSessionId,
        }),
      });

      if (res.ok) {
        const data: BotResponse = await res.json();
        if (!activeSessionId) {
          setActiveSessionId(data.session_id);
          fetchSessions();
        }
        // Replace optimistic message with real ones
        setMessages((prev) => {
          const filtered = prev.filter((m) => m.id !== tempUserMsg.id);
          return [...filtered, data.user_message, data.bot_response];
        });
      } else {
        const errMsg: ChatMessage = {
          id: Date.now() + 1,
          session_id: activeSessionId || 0,
          role: "assistant",
          content: "Sorry, I encountered an error. Please try again.",
          intent: null,
          created_at: new Date().toISOString(),
        };
        setMessages((prev) => [...prev, errMsg]);
      }
    } catch {
      const errMsg: ChatMessage = {
        id: Date.now() + 1,
        session_id: activeSessionId || 0,
        role: "assistant",
        content: "Network error. Please check your connection.",
        intent: null,
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errMsg]);
    } finally {
      setSending(false);
    }
  };

  const handleNewChat = () => {
    setActiveSessionId(null);
    setMessages([]);
  };

  const handleDeleteSession = async (sessionId: number) => {
    try {
      await fetch(`/api/chatbot/sessions/${sessionId}`, {
        method: "DELETE",
        credentials: "include",
      });
      if (activeSessionId === sessionId) {
        setActiveSessionId(null);
        setMessages([]);
      }
      fetchSessions();
    } catch (err) {
      console.error("Failed to delete session:", err);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  if (loading) {
    return (
      <div className="animate-fade-in">
        <div className="flex items-center gap-3">
          <Bot className="h-7 w-7 text-brand-400" />
          <h1 className="text-3xl font-bold tracking-tight text-white">Chatbot Assistant</h1>
        </div>
        <div className="mt-6 space-y-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="glass-card p-5" style={{ transform: "none" }}>
              <LoadingSkeleton className="h-4 w-48" />
              <LoadingSkeleton className="mt-3 h-4 w-full" />
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-[calc(100vh-7rem)] flex-col animate-fade-in">
      {/* Header */}
      <div className="mb-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Bot className="h-7 w-7 text-brand-400" />
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-white">Chatbot Assistant</h1>
            <p className="mt-0.5 text-sm text-slate-400">
              Ask about attendance, schedules, reports, and more
            </p>
          </div>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="btn-ghost flex items-center gap-2 px-3 py-2 text-sm"
          >
            {sidebarOpen ? <PanelLeftClose className="h-4 w-4" /> : <PanelLeft className="h-4 w-4" />}
            <span className="hidden sm:inline">{sidebarOpen ? "Hide" : "Show"}</span>
          </button>
          <button
            onClick={handleNewChat}
            className="btn-primary flex items-center gap-2 px-4 py-2 text-sm"
          >
            <Plus className="h-4 w-4" />
            New Chat
          </button>
        </div>
      </div>

      <div className="flex flex-1 gap-4 overflow-hidden">
        {/* Session sidebar */}
        {sidebarOpen && (
          <div className="w-64 shrink-0 overflow-y-auto rounded-2xl border border-white/[0.06] bg-white/[0.02]">
            <div className="border-b border-white/[0.06] px-4 py-3">
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">Chat History</p>
            </div>
            {sessions.length === 0 ? (
              <div className="flex flex-col items-center p-6 text-center">
                <MessageCircle className="mb-2 h-8 w-8 text-slate-600" />
                <p className="text-sm text-slate-500">No conversations yet.</p>
              </div>
            ) : (
              <div className="divide-y divide-white/[0.04]">
                {sessions.map((s) => (
                  <div
                    key={s.id}
                    className={`group flex cursor-pointer items-center justify-between px-4 py-3 transition-colors hover:bg-white/[0.03] ${
                      activeSessionId === s.id ? "bg-brand-500/10 border-l-2 border-l-brand-500" : ""
                    }`}
                    onClick={() => fetchSessionMessages(s.id)}
                  >
                    <div className="min-w-0 flex-1">
                      <p className={`truncate text-sm font-medium ${activeSessionId === s.id ? "text-brand-300" : "text-slate-300"}`}>
                        {s.title || "Untitled"}
                      </p>
                      <p className="text-xs text-slate-500">
                        {new Date(s.created_at).toLocaleDateString()}
                      </p>
                    </div>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDeleteSession(s.id);
                      }}
                      className="ml-2 hidden rounded-lg p-1 text-slate-500 transition-colors hover:bg-red-500/10 hover:text-red-400 group-hover:block"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Chat area */}
        <div className="flex flex-1 flex-col overflow-hidden rounded-2xl border border-white/[0.06] bg-white/[0.02]">
          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-5">
            {messages.length === 0 ? (
              <div className="flex h-full items-center justify-center">
                <div className="text-center">
                  <div className="mx-auto mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-500/20 to-emerald-500/20 backdrop-blur">
                    <Bot className="h-8 w-8 text-brand-400" />
                  </div>
                  <p className="text-lg font-semibold text-white">Start a Conversation</p>
                  <p className="mt-2 text-sm text-slate-400">
                    Try asking: &quot;What is my attendance?&quot; or &quot;Show active sessions&quot;
                  </p>
                  <div className="mt-5 flex flex-wrap justify-center gap-2">
                    {["My attendance?", "Active sessions", "Class schedule"].map((q) => (
                      <button
                        key={q}
                        onClick={() => { setInput(q); }}
                        className="rounded-xl border border-white/[0.08] bg-white/[0.03] px-4 py-2 text-xs font-medium text-slate-300 transition-all hover:bg-white/[0.06] hover:text-white"
                      >
                        {q}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            ) : (
              <div className="space-y-4">
                {messages.map((msg) => (
                  <div
                    key={msg.id}
                    className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"} animate-slide-up`}
                  >
                    {msg.role !== "user" && (
                      <div className="mr-2 mt-1 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-brand-500/15">
                        <Bot className="h-4 w-4 text-brand-400" />
                      </div>
                    )}
                    <div
                      className={`max-w-[75%] rounded-2xl px-4 py-3 ${
                        msg.role === "user"
                          ? "bg-gradient-to-br from-brand-500 to-brand-700 text-white shadow-lg shadow-brand-500/20"
                          : "border border-white/[0.06] bg-white/[0.04] text-slate-200"
                      }`}
                    >
                      <p className="whitespace-pre-wrap text-sm leading-relaxed">{msg.content}</p>
                      <p className={`mt-1.5 text-[10px] ${
                        msg.role === "user" ? "text-brand-200" : "text-slate-500"
                      }`}>
                        {new Date(msg.created_at).toLocaleTimeString()}
                      </p>
                    </div>
                  </div>
                ))}
                {sending && (
                  <div className="flex justify-start animate-slide-up">
                    <div className="mr-2 mt-1 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-brand-500/15">
                      <Bot className="h-4 w-4 text-brand-400" />
                    </div>
                    <div className="rounded-2xl border border-white/[0.06] bg-white/[0.04] px-5 py-4">
                      <div className="flex gap-1.5">
                        <span className="h-2 w-2 animate-bounce rounded-full bg-brand-400" style={{ animationDelay: "0ms" }} />
                        <span className="h-2 w-2 animate-bounce rounded-full bg-brand-400" style={{ animationDelay: "150ms" }} />
                        <span className="h-2 w-2 animate-bounce rounded-full bg-brand-400" style={{ animationDelay: "300ms" }} />
                      </div>
                    </div>
                  </div>
                )}
                <div ref={messagesEndRef} />
              </div>
            )}
          </div>

          {/* Input */}
          <div className="border-t border-white/[0.06] p-4">
            <div className="flex gap-3">
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                rows={1}
                placeholder="Type your message..."
                className="glass-input flex-1 resize-none px-4 py-3 text-sm"
              />
              <button
                onClick={handleSend}
                disabled={sending || !input.trim()}
                className="btn-primary flex h-[46px] w-[46px] shrink-0 items-center justify-center !rounded-xl disabled:opacity-30"
              >
                <Send className="h-4 w-4" />
              </button>
            </div>
            <p className="mt-2 text-[11px] text-slate-600">
              Press Enter to send, Shift+Enter for new line
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
