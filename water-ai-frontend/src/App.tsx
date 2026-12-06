import React, { useState, useRef, useEffect } from 'react';
import { 
  Command, Mic, MessageSquare, Activity, Library, 
  Workflow, Plus, Settings, ArrowUpRight, X, Check 
} from 'lucide-react';

// 1. Types defined right here, no external imports needed
type Message = {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  innerMonologue?: string;
  requiresApproval?: boolean;
  proposal?: { tool: string; args: unknown };
  action_id?: number;
};

// 2. The hook defined right here
function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isRecording, setIsRecording] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  const sendMessage = async (content: string) => {
    setMessages((current) => [...current, { id: `user-${Date.now()}`, role: 'user', content }]);
    setIsLoading(true);
    console.log("Sending message:", content);

    try {
      const response = await fetch(
        `http://localhost:8000/chat/test-session-123?message=${encodeURIComponent(content)}&username=Temitope`,
        { method: 'POST' }
      );

      if (!response.ok) throw new Error('Backend connection failed');
      const data = await response.json();

      if (data.status === 'AWAITING_USER_APPROVAL') {
        setMessages((current) => [
          ...current,
          {
            id: `ai-${Date.now()}`,
            role: 'assistant',
            content: data.speech_hint || "I need your approval to proceed.",
            requiresApproval: true,
            proposal: data.proposal,
          },
        ]);
      } else {
        setMessages((current) => [
          ...current,
          {
            id: `ai-${Date.now()}`,
            role: 'assistant',
            content: data.text || "I processed your request.",
          },
        ]);
      }
    } catch (error) {
      setMessages((current) => [
        ...current,
        { id: `err-${Date.now()}`, role: 'assistant', content: "Error: Could not connect to Water AI Core. Is the backend running?" },
      ]);
    } finally {
      setIsLoading(false);
    }
  };
    
  const handleApproval = async (msgId: string, isApproved: boolean) => {
    // 1. Find the specific message the user clicked on
    const msg = messages.find(m => m.id === msgId);

    // 2. Safety check: ensure we have the proposal AND the action_id from the backend
    if (!msg || !msg.proposal || !msg.action_id) {
    console.error("Missing action_id or proposal");
    return;
  }

    // 3. Turn on global loading spinner
    setIsLoading(true);

    try {
      // 3. send the data to the Python backend via QUERY PARAMETERS, not JSON body
      const response = await fetch(
        `http://localhost:8000/approve/test-session-123?username=Temitope`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            tool_name: msg.proposal.tool,
            tool_args: msg.proposal.args
          })
        }
      );

      // 5. Read the JSON response from Python
      const data = await response.json();

      if (isApproved) {
        // 6. Add a BRAND NEW message to the chat (Never change the old one!)
        setMessages(current => [
          ...current,
          { id: `ai-${Date.now()}`, role: 'assistant', content: data.response_text || "Tool executed successfully." }
        ]);
      } else {
        // If rejected, show the rejection message
        setMessages(current => [
          ...current,
        { id: `err-${Date.now()}`, role: 'assistant', content: "Error: Failed to process approval." }
        ]);
      }
    } finally {
      setIsLoading(false);
    }
  };

  return {
    messages,
    isLoading,
    error: null,
    isRecording,
    setIsRecording,
    sendMessage,
    handleApproval,
  };
}

// 3. The Main App Component
export default function App() {
  const {
    messages,
    isLoading,
    isRecording,
    setIsRecording,
    sendMessage,
    handleApproval,
  } = useChat();

  const [input, setInput] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSubmit = async (e?: React.FormEvent) => {
    e?.preventDefault();
    if (!input.trim() || isLoading) return;
    
    await sendMessage(input);
    setInput('');
  };

  const toggleRecording = () => {
    setIsRecording(!isRecording);
    // Actual voice logic will be added later
  };

  const quickActions = [
    'Research a topic',
    'Analyze a dataset',
    'Draft something ambitious',
  ];

  return (
    <div className="bg-[#040006] text-white flex flex-col h-screen w-screen overflow-hidden font-sans">
      {/* Grid Background */}
      <div 
        className="fixed inset-0 opacity-[0.03] pointer-events-none"
        style={{
          backgroundImage: `
            linear-gradient(to right, rgba(255,255,255,0.1) 1px, transparent 1px),
            linear-gradient(to bottom, rgba(255,255,255,0.1) 1px, transparent 1px)
          `,
          backgroundSize: '64px 64px'
        }}
      />

      {/* Header */}
      <header className="border-b border-white/10 flex justify-between items-center px-8 py-4 shrink-0 h-16 bg-[#040006]/80 backdrop-blur-md relative z-10">
        <div className="flex items-center gap-5">
          <div>
            <div className="font-serif text-xl tracking-[0.18em]">WATER / AI</div>
            <div className="font-mono text-white/40 text-[9px] tracking-[0.2em] mt-1">
              EXECUTIVE INTELLIGENCE SYSTEM
            </div>
          </div>
        </div>

        <div className="font-mono text-white/45 text-[10px] tracking-[0.2em] hidden md:block">
          COMMAND CENTER / SESSION 0042
        </div>

        <div className="flex items-center gap-6">
          <button className="flex items-center gap-2 text-white/60 hover:text-white transition-colors">
            <Command className="w-3.5 h-3.5" />
            <span className="text-[10px]">⌘ K</span>
          </button>
          
          <button 
            onClick={toggleRecording}
            className={`flex items-center gap-2 transition-colors ${
              isRecording ? 'text-[#EA4C02] animate-pulse' : 'text-white/60 hover:text-white'
            }`}
          >
            <Mic className="w-3.5 h-3.5" />
            <span className="text-[10px]">{isRecording ? 'RECORDING' : 'VOICE'}</span>
          </button>

          <div className="flex items-center gap-2">
            <span className="w-1.5 h-1.5 bg-emerald-400 rounded-full shadow-[0px_0px_10px_rgba(74,222,128,0.8)]" />
            <span className="text-[10px]">CORE ONLINE</span>
          </div>

          <div className="w-8 h-8 rounded-full border border-white/25 flex items-center justify-center text-xs font-mono">
            T
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="flex flex-1 overflow-hidden relative z-10">
        {/* Left Sidebar */}
        <aside className="w-[240px] border-r border-white/10 p-6 flex flex-col bg-[#040006]/50 backdrop-blur-sm hidden lg:flex">
          <div className="font-mono text-white/40 text-[10px] tracking-[0.18em] mb-4">
            WORKSPACE / TEMITOPE
          </div>
          
          <nav className="flex flex-col gap-1 mb-6">
            <button className="flex items-center gap-3 px-3 py-2 text-[11px] text-white bg-[#BA0035]/10 border-l-2 border-[#EA4C02] rounded-r">
              <Plus className="w-3.5 h-3.5 text-[#EA4C02]" />
              New session
            </button>
            <button className="flex items-center gap-3 px-3 py-2 text-[11px] text-white/50 hover:text-white/80 transition-colors">
              <MessageSquare className="w-3.5 h-3.5" />
              Conversations
            </button>
            <button className="flex items-center gap-3 px-3 py-2 text-[11px] text-white/50 hover:text-white/80 transition-colors">
              <Activity className="w-3.5 h-3.5" />
              Agent runs
            </button>
            <button className="flex items-center gap-3 px-3 py-2 text-[11px] text-white/50 hover:text-white/80 transition-colors">
              <Library className="w-3.5 h-3.5" />
              Knowledge
            </button>
            <button className="flex items-center gap-3 px-3 py-2 text-[11px] text-white/50 hover:text-white/80 transition-colors">
              <Workflow className="w-3.5 h-3.5" />
              Automations
            </button>
          </nav>

          <div className="mt-auto">
            <div className="border-t border-white/10 pt-4">
              <div className="font-mono text-white/35 text-[10px] tracking-[0.18em] mb-4">
                SYSTEM
              </div>
              <button className="flex items-center gap-3 text-[11px] text-white/50 hover:text-white/80 transition-colors">
                <Settings className="w-3.5 h-3.5" />
                Settings
              </button>
            </div>
            <div className="font-mono text-white/20 text-[9px] tracking-[0.16em] mt-8">
              WATER AI / v2.4.1
            </div>
          </div>
        </aside>

        {/* Center Chat Area */}
        <main className="flex-1 flex flex-col min-w-0">
          {/* Messages Container */}
          <div className="flex-1 overflow-y-auto p-8">
            {messages.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center">
                <h1 className="font-serif text-[46px] text-white/90 mb-3 text-center">
                  Hello Temitope, What is our mission today?
                </h1>
                <p className="font-mono text-white/45 text-[11px] mb-6 text-center">
                  The core is ready. Give it a direction.
                </p>
                <div className="flex gap-3 flex-wrap justify-center">
                  {quickActions.map((action) => (
                    <button
                      key={action}
                      onClick={() => setInput(action)}
                      className="px-4 py-2 text-[10px] bg-white/5 border border-white/10 rounded hover:bg-white/10 transition-colors"
                    >
                      {action}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              <div className="max-w-[800px] mx-auto space-y-4">
                {messages.map((msg) => (
                  <div
                    key={msg.id}
                    className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                  >
                    <div
                      className={`max-w-[85%] p-4 rounded-lg ${
                        msg.role === 'user'
                          ? 'bg-[#109CDA]/10 border border-[#109CDA]/20'
                          : 'bg-white/5 border border-white/10'
                      }`}
                    >
                      {msg.innerMonologue && (
                        <div className="font-mono text-[9px] text-white/30 mb-2 pb-2 border-b border-white/5">
                          // {msg.innerMonologue}
                        </div>
                      )}
                      <p className="text-[14px] leading-relaxed whitespace-pre-wrap">{msg.content}</p>
                      
                      {msg.requiresApproval && msg.proposal && (
                        <div className="mt-4 p-3 border border-[#EA4C02]/30 bg-[#EA4C02]/5 rounded">
                          <div className="font-mono text-[#EA4C02] text-[10px] tracking-[0.16em] mb-2 flex items-center gap-2">
                            <Activity className="w-3 h-3" />
                            ACTION REQUIRES APPROVAL
                          </div>
                          <div className="font-mono text-white/60 text-[11px] mb-2">
                            Tool: <span className="text-white">{msg.proposal.tool}</span>
                          </div>
                          <pre className="font-mono text-white/40 text-[10px] bg-black/40 p-2 rounded mb-3 overflow-x-auto">
                            {JSON.stringify(msg.proposal.args, null, 2)}
                          </pre>
                          <div className="flex gap-2">
                            <button 
                              onClick={() => handleApproval(msg.id, true)}
                              disabled={isLoading}
                              className="flex items-center gap-1.5 bg-[#109CDA]/20 hover:bg-[#109CDA]/30 text-[#109CDA] border border-[#109CDA]/30 px-3 py-1.5 rounded text-[10px] tracking-wider transition-colors disabled:opacity-50"
                            >
                              <Check className="w-3 h-3" /> APPROVE
                            </button>
                            <button 
                              onClick={() => handleApproval(msg.id, false)}
                              disabled={isLoading}
                              className="flex items-center gap-1.5 bg-white/5 hover:bg-white/10 text-white/60 border border-white/10 px-3 py-1.5 rounded text-[10px] tracking-wider transition-colors disabled:opacity-50"
                            >
                              <X className="w-3 h-3" /> DENY
                            </button>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
                
                {isLoading && (
                  <div className="flex justify-start">
                    <div className="bg-white/5 border border-white/10 rounded-lg p-4 flex items-center gap-3">
                      <div className="flex gap-1">
                        <div className="w-1.5 h-1.5 bg-[#109CDA] rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                        <div className="w-1.5 h-1.5 bg-[#109CDA] rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                        <div className="w-1.5 h-1.5 bg-[#109CDA] rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                      </div>
                      <span className="font-mono text-[10px] text-white/40">PROCESSING</span>
                    </div>
                  </div>
                )}
                <div ref={messagesEndRef} />
              </div>
            )}
          </div>

          {/* Input Area */}
          <div className="p-6 pt-2 bg-[#040006]">
            <form onSubmit={handleSubmit} className="max-w-[800px] mx-auto bg-white/5 border border-white/10 rounded-lg p-4 backdrop-blur-md">
              <div className="font-mono text-white/35 text-[9px] tracking-[0.18em] mb-2">
                DIRECTIVE
              </div>
              <div className="flex items-end gap-3">
                <button
                  type="button"
                  onClick={toggleRecording}
                  className={`w-9 h-9 flex items-center justify-center border border-white/20 rounded hover:bg-white/10 transition-colors ${
                    isRecording ? 'text-[#EA4C02] border-[#EA4C02]/50 bg-[#EA4C02]/10' : 'text-white/60'
                  }`}
                >
                  {isRecording ? <div className="w-2 h-2 bg-[#EA4C02] rounded-sm animate-pulse" /> : <Mic className="w-4 h-4" />}
                </button>
                
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  placeholder="Tell the core what to do…"
                  className="flex-1 bg-transparent text-white text-[15px] outline-none py-1.5 placeholder:text-white/20"
                  disabled={isLoading}
                />
                
                <button
                  type="submit"
                  disabled={!input.trim() || isLoading}
                  className="w-9 h-9 bg-[#109CDA] hover:bg-[#0d8bc2] disabled:opacity-50 disabled:cursor-not-allowed rounded flex items-center justify-center transition-colors"
                >
                  <ArrowUpRight className="w-5 h-5 text-[#040006]" />
                </button>
              </div>
              <div className="font-mono text-white/25 text-[9px] mt-3">
                Enter to send · Shift + Enter for new line · Click mic to speak
              </div>
            </form>
          </div>
        </main>

        {/* Right Sidebar - Telemetry */}
        <aside className="w-[260px] border-l border-white/10 p-6 bg-[#040006]/50 backdrop-blur-sm hidden xl:flex flex-col">
          <div className="flex items-center gap-2 mb-6">
            <span className="w-1.5 h-1.5 bg-[#109CDA] rounded-full shadow-[0px_0px_8px_#109CDA]" />
            <span className="font-mono text-white/60 text-[10px] tracking-[0.18em]">AGENT TELEMETRY</span>
          </div>

          <div className="mb-8">
            <div className="flex justify-between items-center mb-2">
              <span className="font-mono text-white/45 text-[10px]">READINESS</span>
              <span className="font-mono text-white/70 text-[10px]">92%</span>
            </div>
            <div className="h-1 bg-white/10 rounded-full overflow-hidden">
              <div className="h-full w-[92%] bg-[#109CDA]/70 rounded-full" />
            </div>
          </div>

          <div className="border-t border-white/10 pt-4 mb-8">
            <div className="font-mono text-white/30 text-[9px] tracking-[0.16em] mb-4">
              EXECUTION TIMELINE
            </div>
            <div className="space-y-4">
              <div className="flex items-center gap-3 text-[10px] text-white/35">
                <span className="w-2 h-2 rounded-full border border-white/25 flex items-center justify-center">
                  <span className="w-1 h-1 bg-white/50 rounded-full" />
                </span>
                Intent detected
              </div>
              <div className="flex items-center gap-3 text-[10px] text-white/35">
                <span className="w-2 h-2 rounded-full border border-white/25" />
                Plan assembled
              </div>
              <div className="flex items-center gap-3 text-[10px] text-[#EA4C02]">
                <span className="w-2 h-2 rounded-full border border-[#EA4C02]/50 flex items-center justify-center">
                  <span className="w-1 h-1 bg-[#EA4C02] rounded-full animate-pulse" />
                </span>
                Approval gate
              </div>
            </div>
          </div>

          <div className="border-t border-white/10 pt-4">
            <div className="font-mono text-white/35 text-[10px] tracking-[0.18em] mb-4">
              AVAILABLE TOOLS
            </div>
            <div className="space-y-3">
              {['Browser research', 'File analysis', 'Calendar', 'Email', 'Code runner'].map((tool) => (
                <div key={tool} className="flex items-center gap-3 text-[10px] text-white/50">
                  <span className="w-1.5 h-1.5 bg-white/20 rounded-full" />
                  {tool}
                </div>
              ))}
            </div>
          </div>

          <div className="mt-auto border-t border-white/10 pt-4">
            <div className="font-mono text-white/65 text-[10px] tracking-[0.16em] mb-2">
              CONTROL MODE
            </div>
            <p className="font-mono text-white/40 text-[10px] leading-5">
              You stay in the loop. Actions pause when approval is required.
            </p>
            <div className="flex items-center justify-between mt-4">
              <span className="font-mono text-white/45 text-[9px]">Ask before actions</span>
              <input 
                type="checkbox" 
                defaultChecked 
                className="accent-[#109CDA] w-3.5 h-3.5 cursor-pointer"
              />
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}