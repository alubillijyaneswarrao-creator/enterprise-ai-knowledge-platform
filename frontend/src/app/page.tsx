'use client';

import React, { useState, useEffect, useRef } from 'react';
import { 
  MessageSquare, FileText, BarChart3, Upload, Trash2, 
  Send, Bot, ChevronRight, ShieldCheck, Database, Cpu, 
  Clock, Coins, User as UserIcon, AlertCircle, RefreshCw,
  LogOut, Settings, CheckCircle2, Loader2, Sparkles, Terminal,
  Plus, Copy, Search, HelpCircle, HardDrive, ArrowUpRight
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const MOCK_CONVERSATIONS = [
  { id: '1', title: 'Q3 Financial Margins Analysis', created_at: '2026-07-14T12:00:00Z', updated_at: '2026-07-14T12:00:00Z' },
  { id: '2', title: 'Metadata Schema SQL Helper', created_at: '2026-07-13T10:30:00Z', updated_at: '2026-07-13T10:30:00Z' },
  { id: '3', title: 'Engineering Onboarding FAQ', created_at: '2026-07-12T15:45:00Z', updated_at: '2026-07-12T15:45:00Z' },
];

const MOCK_MESSAGES: Record<string, any[]> = {
  '1': [
    { id: 'm1', sender: 'user', content: 'What were the Q3 margins for our retail sector and can you calculate the profit variance?' },
    { 
      id: 'm2', 
      sender: 'assistant', 
      content: '### Q3 Retail Margin Analysis\n\nBased on our internal financial reports, the retail sector recorded a **gross margin of 32.4%** in Q3, representing a slight decline from Q2 (33.1%).\n\nTo calculate the variance, I ran a sandboxed Python computation comparing actual gross profit ($8.1M) against target projections ($8.5M):\n\n- **Target Project:** $8,500,000\n- **Actual Result:** $8,100,000\n- **Profit Variance:** -$400,000 (-4.7% deviation)\n\nThe principal cause of this variance was an increase in logistics overhead costs.',
      latency_ms: 1240,
      citations: [
        { source_index: 1, document_id: 'doc-fin-101', chunk_index: 2, content: 'Retail division Q3 margins finished at 32.4% on gross revenue of $25M.' }
      ]
    }
  ],
  '2': [
    { id: 'm3', sender: 'user', content: 'Show me the top 3 users by query count from the metadata logs.' },
    {
      id: 'm4',
      sender: 'assistant',
      content: 'I executed a read-only analytical query against the platform metadata schema:\n\n```sql\nSELECT full_name, email, count(messages.id) as query_count \nFROM users \nJOIN conversations ON users.id = conversations.user_id\nJOIN messages ON conversations.id = messages.conversation_id\nWHERE messages.sender = \'user\'\nGROUP BY users.id\nORDER BY query_count DESC\nLIMIT 3;\n```\n\nHere are the top active platform users:\n\n| Full Name | Email | Query Count |\n| --- | --- | --- |\n| Jane Doe | jdoe@enterprise.com | 142 |\n| Richard Roe | rroe@enterprise.com | 98 |\n| Alice Smith | asmith@enterprise.com | 64 |\n\nAll queries were validated against the security parser to prevent SQL injection.',
      latency_ms: 820
    }
  ],
  '3': []
};

const MOCK_DOCUMENTS = [
  { id: 'doc-1', title: 'Q3_Financial_Performance.pdf', file_size: 2450302, status: 'completed', uploaded_by_id: 'u1', created_at: '2026-07-14T10:00:00Z' },
  { id: 'doc-2', title: 'Database_Queries_Guide.docx', file_size: 104523, status: 'completed', uploaded_by_id: 'u1', created_at: '2026-07-13T09:15:00Z' },
  { id: 'doc-3', title: 'Employee_Onboarding_Rules.xlsx', file_size: 512942, status: 'completed', uploaded_by_id: 'u2', created_at: '2026-07-12T11:00:00Z' },
  { id: 'doc-4', title: 'Ad_Campaign_Visuals.png', file_size: 4092100, status: 'processing', uploaded_by_id: 'u1', created_at: '2026-07-14T15:00:00Z' }
];

const MOCK_AUDIT_LOGS = [
  { id: 'a1', action: 'USER_LOGIN', resource: 'auth/login', details: 'Successful JWT authentication for jdoe@enterprise.com', created_at: '2026-07-14T15:10:00Z', user_name: 'Jane Doe' },
  { id: 'a2', action: 'SUBMIT_CHAT_QUERY', resource: 'conv_1', details: 'Query: Q3 financial margins variance logic', created_at: '2026-07-14T12:00:00Z', user_name: 'Jane Doe' },
  { id: 'a3', action: 'DOCUMENT_UPLOAD', resource: 'doc-4', details: 'File: Ad_Campaign_Visuals.png (4.0MB)', created_at: '2026-07-14T15:00:00Z', user_name: 'Jane Doe' },
  { id: 'a4', action: 'DATABASE_QUERY', resource: 'sql_agent', details: 'Executed select count user analytics', created_at: '2026-07-13T10:30:00Z', user_name: 'Richard Roe' }
];

export default function Dashboard() {
  const [activeView, setActiveView] = useState<'chat' | 'documents' | 'admin'>('chat');
  const [conversations, setConversations] = useState(MOCK_CONVERSATIONS);
  const [activeConvId, setActiveConvId] = useState<string | null>('1');
  const [messages, setMessages] = useState<any[]>([]);
  const [queryText, setQueryText] = useState('');
  const [isSending, setIsSending] = useState(false);
  const [selectedCitation, setSelectedCitation] = useState<any | null>(null);
  
  const [documents, setDocuments] = useState(MOCK_DOCUMENTS);
  const [uploadProgress, setUploadProgress] = useState<number | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  
  const [auditLogs, setAuditLogs] = useState(MOCK_AUDIT_LOGS);

  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (activeConvId) {
      setMessages(MOCK_MESSAGES[activeConvId] || []);
    } else {
      setMessages([]);
    }
    setSelectedCitation(null);
  }, [activeConvId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleCreateChat = () => {
    const newId = String(conversations.length + 1);
    const newChat = {
      id: newId,
      title: `New Chat Thread ${newId}`,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString()
    };
    setConversations([newChat, ...conversations]);
    setActiveConvId(newId);
    MOCK_MESSAGES[newId] = [];
  };

  const handleSendQuery = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!queryText.trim() || !activeConvId) return;

    const userMessage = {
      id: `u-${Date.now()}`,
      sender: 'user',
      content: queryText
    };

    setMessages(prev => [...prev, userMessage]);
    setQueryText('');
    setIsSending(true);

    setTimeout(() => {
      let responseContent = '### Execution Results\n\nI searched your uploaded materials, but could not locate details matching this. Here is the local fallback response.';
      let latency = 450;

      const lower = userMessage.content.toLowerCase();
      if (lower.includes('calculate') || lower.includes('python') || lower.includes('math') || lower.includes('variance')) {
        responseContent = '### Sandboxed Python Execution Output\n\nCalculated profit variance using the mathematical parser:\n\n```python\nvariance = (8100000 - 8500000) / 8500000\nprint(f"Variance: {variance * 100:.2f}%")\n```\n\nOutput log:\n```\nVariance: -4.71%\n```';
        latency = 1100;
      } else if (lower.includes('sql') || lower.includes('select') || lower.includes('table') || lower.includes('database')) {
        responseContent = '### SQL Query Execution\n\nFetched logs query via SQL Agent:\n\n```sql\nSELECT action, count(id) FROM audit_logs GROUP BY action;\n```\n\n| Action | Count |\n| --- | --- |\n| USER_LOGIN | 1 |\n| DOCUMENT_UPLOAD | 1 |\n| SUBMIT_CHAT_QUERY | 2 |\n\nAll operations resolved on read-only schemas.';
        latency = 920;
      } else if (lower.includes('margin') || lower.includes('retail') || lower.includes('report')) {
        responseContent = '### RAG Synthesis\n\nBased on your documents, the retail sector Q3 gross margins ended at **32.4%** [1]. This represents an overall reduction in shipping cost efficiency.';
        latency = 1350;
      }

      const assistantMessage = {
        id: `a-${Date.now()}`,
        sender: 'assistant',
        content: responseContent,
        latency_ms: latency,
        citations: lower.includes('margin') ? [
          { source_index: 1, document_id: 'doc-fin-101', chunk_index: 2, content: 'Retail division Q3 margins finished at 32.4% on gross revenue of $25M.' }
        ] : []
      };

      setMessages(prev => [...prev, assistantMessage]);
      setIsSending(false);
    }, 1500);
  };

  const handleUploadFile = (file: File) => {
    setUploadProgress(10);
    const interval = setInterval(() => {
      setUploadProgress(prev => {
        if (prev === null) return null;
        if (prev >= 100) {
          clearInterval(interval);
          setTimeout(() => {
            const newDoc = {
              id: `doc-${Date.now()}`,
              title: file.name,
              file_size: file.size,
              status: 'completed',
              uploaded_by_id: 'u1',
              created_at: new Date().toISOString()
            };
            setDocuments([newDoc, ...documents]);
            setUploadProgress(null);
          }, 300);
          return 100;
        }
        return prev + 25;
      });
    }, 400);
  };

  return (
    <div className="flex h-screen w-screen bg-[#030712] text-slate-100 overflow-hidden font-sans relative">
      {/* Neo-Glow Background Blurs */}
      <div className="absolute top-[-10%] right-[-10%] w-[600px] h-[600px] bg-purple-600/10 rounded-full blur-[140px] pointer-events-none" />
      <div className="absolute bottom-[-10%] left-[-10%] w-[600px] h-[600px] bg-indigo-600/10 rounded-full blur-[140px] pointer-events-none" />
      <div className="absolute top-[30%] left-[20%] w-[400px] h-[400px] bg-pink-500/5 rounded-full blur-[120px] pointer-events-none" />

      {/* Cybernetic Glass Sidebar */}
      <aside className="w-80 h-full bg-[#080b16]/75 backdrop-blur-xl border-r border-white/5 flex flex-col z-20 shadow-[8px_0_32px_rgba(0,0,0,0.5)]">
        {/* Brand Section */}
        <div className="p-6 border-b border-white/5 flex items-center space-x-3.5 relative overflow-hidden group">
          <div className="absolute inset-0 bg-gradient-to-r from-purple-500/5 to-indigo-500/5 opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
          <div className="p-3 bg-gradient-to-br from-purple-500 to-indigo-600 rounded-xl shadow-[0_0_20px_rgba(139,92,246,0.3)]">
            <Sparkles className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-sm font-bold tracking-wider uppercase text-white bg-clip-text">Enterprise AI</h1>
            <span className="text-[10px] text-purple-400 font-bold tracking-widest uppercase block mt-0.5">Knowledge Engine</span>
          </div>
        </div>

        {/* Sidebar Nav */}
        <nav className="p-4 space-y-1.5">
          <button 
            onClick={() => setActiveView('chat')}
            className={`w-full flex items-center space-x-3.5 px-4 py-3 rounded-xl transition-all duration-300 relative group overflow-hidden ${
              activeView === 'chat' 
                ? 'bg-gradient-to-r from-purple-500/10 to-indigo-500/10 border border-purple-500/20 text-purple-300' 
                : 'text-slate-400 hover:text-slate-100 hover:bg-white/5 border border-transparent'
            }`}
          >
            <MessageSquare className="w-4 h-4 shrink-0" />
            <span className="text-xs font-semibold tracking-wide">Agent Workspace</span>
            {activeView === 'chat' && (
              <span className="absolute right-3 w-1.5 h-1.5 bg-purple-500 rounded-full shadow-[0_0_8px_#a855f7]" />
            )}
          </button>
          
          <button 
            onClick={() => setActiveView('documents')}
            className={`w-full flex items-center space-x-3.5 px-4 py-3 rounded-xl transition-all duration-300 relative group overflow-hidden ${
              activeView === 'documents' 
                ? 'bg-gradient-to-r from-purple-500/10 to-indigo-500/10 border border-purple-500/20 text-purple-300' 
                : 'text-slate-400 hover:text-slate-100 hover:bg-white/5 border border-transparent'
            }`}
          >
            <FileText className="w-4 h-4 shrink-0" />
            <span className="text-xs font-semibold tracking-wide">Knowledge Hub</span>
            {activeView === 'documents' && (
              <span className="absolute right-3 w-1.5 h-1.5 bg-purple-500 rounded-full shadow-[0_0_8px_#a855f7]" />
            )}
          </button>

          <button 
            onClick={() => setActiveView('admin')}
            className={`w-full flex items-center space-x-3.5 px-4 py-3 rounded-xl transition-all duration-300 relative group overflow-hidden ${
              activeView === 'admin' 
                ? 'bg-gradient-to-r from-purple-500/10 to-indigo-500/10 border border-purple-500/20 text-purple-300' 
                : 'text-slate-400 hover:text-slate-100 hover:bg-white/5 border border-transparent'
            }`}
          >
            <BarChart3 className="w-4 h-4 shrink-0" />
            <span className="text-xs font-semibold tracking-wide">Admin Control</span>
            {activeView === 'admin' && (
              <span className="absolute right-3 w-1.5 h-1.5 bg-purple-500 rounded-full shadow-[0_0_8px_#a855f7]" />
            )}
          </button>
        </nav>

        {/* Chat Thread Panel (Internal Nested Box) */}
        {activeView === 'chat' && (
          <div className="flex-1 flex flex-col min-h-0 border-t border-white/5 mt-2 bg-black/20">
            <div className="p-4 flex items-center justify-between">
              <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest">Active Sessions</span>
              <button 
                onClick={handleCreateChat}
                className="flex items-center space-x-1 px-2.5 py-1.5 bg-purple-500/10 hover:bg-purple-500/20 text-purple-300 border border-purple-500/20 rounded-lg text-[10px] font-bold tracking-wider uppercase transition-all duration-300 hover:scale-[1.02]"
              >
                <Plus className="w-3 h-3" />
                <span>New Chat</span>
              </button>
            </div>
            <div className="flex-1 overflow-y-auto px-3 pb-3 space-y-1 scrollbar-thin">
              {conversations.map(conv => (
                <button
                  key={conv.id}
                  onClick={() => setActiveConvId(conv.id)}
                  className={`w-full text-left px-3.5 py-3 rounded-xl text-xs transition-all duration-300 flex items-center justify-between border ${
                    activeConvId === conv.id 
                      ? 'bg-white/5 border-purple-500/30 text-purple-200 font-semibold shadow-[inset_0_1px_0_rgba(255,255,255,0.05)]' 
                      : 'border-transparent text-slate-400 hover:bg-white/5 hover:text-slate-200'
                  }`}
                >
                  <div className="flex items-center space-x-3 min-w-0">
                    <MessageSquare className="w-3.5 h-3.5 text-purple-400/70 shrink-0" />
                    <span className="truncate">{conv.title}</span>
                  </div>
                  <ChevronRight className={`w-3.5 h-3.5 transition-transform duration-300 ${activeConvId === conv.id ? 'translate-x-0.5 opacity-100' : 'opacity-0'}`} />
                </button>
              ))}
            </div>
          </div>
        )}

        {/* User Card */}
        <div className="p-4 border-t border-white/5 bg-black/10 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="relative">
              <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-purple-500 to-pink-500 flex items-center justify-center font-bold text-xs text-white">JD</div>
              <span className="absolute bottom-0 right-0 w-2.5 h-2.5 bg-emerald-500 border-2 border-slate-900 rounded-full" />
            </div>
            <div>
              <span className="text-xs font-bold text-slate-200 block leading-none">Jane Doe</span>
              <span className="text-[9px] font-semibold text-purple-400 block tracking-wider mt-1 uppercase">Staff Architect</span>
            </div>
          </div>
          <button className="p-2 text-slate-500 hover:text-slate-200 hover:bg-white/5 rounded-xl transition-all duration-300">
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </aside>

      {/* Main Panel */}
      <div className="flex-1 h-full flex flex-col z-10 min-w-0 bg-slate-950/40 relative">
        {/* Top Header */}
        <header className="h-20 border-b border-white/5 bg-slate-950/20 backdrop-blur-md flex items-center justify-between px-8 z-10">
          <div className="flex items-center space-x-3 text-xs">
            <span className="text-slate-500 font-semibold uppercase tracking-wider">Console</span>
            <ChevronRight className="w-3.5 h-3.5 text-slate-700" />
            <span className="text-purple-300 font-bold uppercase tracking-widest">{activeView} Workspace</span>
          </div>

          <div className="flex items-center space-x-4">
            <div className="px-3.5 py-1.5 bg-emerald-500/10 border border-emerald-500/20 rounded-full flex items-center space-x-2 text-[10px] text-emerald-400 font-bold tracking-widest uppercase shadow-[0_0_15px_rgba(16,185,129,0.1)]">
              <ShieldCheck className="w-3.5 h-3.5" />
              <span>Security Verified</span>
            </div>
            <button className="p-2.5 bg-white/5 hover:bg-white/10 border border-white/5 hover:border-white/10 rounded-xl text-slate-400 hover:text-slate-100 transition-all duration-300">
              <Settings className="w-4 h-4" />
            </button>
          </div>
        </header>

        {/* View Layout Container */}
        <main className="flex-1 overflow-hidden relative">
          <AnimatePresence mode="wait">
            
            {/* View: Chat Area */}
            {activeView === 'chat' && (
              <motion.div 
                key="chat-view"
                initial={{ opacity: 0, y: 15 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -15 }}
                transition={{ duration: 0.3 }}
                className="h-full flex w-full"
              >
                <div className="flex-1 flex flex-col h-full relative">
                  
                  {/* Messages Area */}
                  <div className="flex-1 overflow-y-auto p-8 space-y-6 scrollbar-thin">
                    {messages.length === 0 ? (
                      <div className="h-full flex flex-col items-center justify-center text-center p-6">
                        <div className="w-16 h-16 bg-gradient-to-br from-purple-500 to-indigo-600 rounded-2xl flex items-center justify-center shadow-[0_8px_30px_rgba(139,92,246,0.3)] mb-6 animate-pulse">
                          <Bot className="w-8 h-8 text-white" />
                        </div>
                        <h2 className="text-xl font-extrabold text-white tracking-wide">Enterprise Assistant Agent</h2>
                        <p className="text-xs text-slate-400 max-w-sm mt-3 leading-relaxed">
                          Submit a prompt to run multi-agent workflows. Use keyword formulas:
                        </p>
                        <div className="grid grid-cols-2 gap-3 mt-6 max-w-lg">
                          <div className="p-3.5 bg-white/5 border border-white/5 rounded-xl text-left text-xs hover:border-purple-500/20 transition-all duration-300 cursor-pointer">
                            <span className="font-bold text-purple-400 block mb-1">📐 Variance Analytics</span>
                            <span className="text-[10px] text-slate-500">Triggers python execution sandbox to calculate numbers.</span>
                          </div>
                          <div className="p-3.5 bg-white/5 border border-white/5 rounded-xl text-left text-xs hover:border-purple-500/20 transition-all duration-300 cursor-pointer">
                            <span className="font-bold text-purple-400 block mb-1">🗄️ Metadata Database</span>
                            <span className="text-[10px] text-slate-500">Instructs SQL subagent to execute read-only queries.</span>
                          </div>
                        </div>
                      </div>
                    ) : (
                      messages.map((msg, i) => (
                        <div 
                          key={msg.id || i}
                          className={`flex ${msg.sender === 'user' ? 'justify-end' : 'justify-start'}`}
                        >
                          <div className={`max-w-2xl rounded-2xl p-6 border transition-all duration-300 ${
                            msg.sender === 'user' 
                              ? 'bg-gradient-to-br from-purple-600/20 to-indigo-600/20 border-purple-500/30 text-slate-100 rounded-tr-none shadow-[0_8px_32px_rgba(139,92,246,0.05)]' 
                              : 'bg-[#0f1324]/80 backdrop-blur-md border-white/5 text-slate-200 rounded-tl-none shadow-[0_8px_32px_rgba(0,0,0,0.3)]'
                          }`}>
                            <div className="flex items-center justify-between mb-3.5 text-[10px] text-slate-500">
                              <span className="font-bold tracking-wider uppercase flex items-center space-x-2">
                                {msg.sender === 'user' ? (
                                  <>
                                    <UserIcon className="w-3.5 h-3.5 text-purple-400" />
                                    <span>Employee User</span>
                                  </>
                                ) : (
                                  <>
                                    <Bot className="w-3.5 h-3.5 text-purple-400" />
                                    <span className="text-purple-400">Coordinator Agent</span>
                                  </>
                                )}
                              </span>
                              {msg.latency_ms && (
                                <span className="flex items-center space-x-1.5 text-slate-500 font-semibold bg-white/5 px-2 py-0.5 rounded-full">
                                  <Clock className="w-3 h-3 text-purple-400" />
                                  <span>{msg.latency_ms}ms</span>
                                </span>
                              )}
                            </div>
                            
                            <div className="prose prose-invert text-xs leading-relaxed space-y-2 whitespace-pre-wrap font-medium">
                              {msg.content}
                            </div>

                            {msg.citations && msg.citations.length > 0 && (
                              <div className="mt-4 pt-3.5 border-t border-white/5">
                                <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest block mb-2.5">Context Citations:</span>
                                <div className="flex flex-wrap gap-2">
                                  {msg.citations.map((cit: any) => (
                                    <button
                                      key={cit.source_index}
                                      onClick={() => setSelectedCitation(cit)}
                                      className="text-[10px] px-3 py-1.5 bg-purple-500/10 hover:bg-purple-500/20 border border-purple-500/20 rounded-lg text-purple-300 font-semibold transition-all duration-300 hover:scale-[1.02]"
                                    >
                                      [{cit.source_index}] {cit.document_id}
                                    </button>
                                  ))}
                                </div>
                              </div>
                            )}
                          </div>
                        </div>
                      ))
                    )}
                    {isSending && (
                      <div className="flex justify-start">
                        <div className="bg-[#0f1324]/50 border border-white/5 rounded-2xl p-6 shadow-xl flex items-center space-x-3.5">
                          <Loader2 className="w-4 h-4 text-purple-400 animate-spin" />
                          <span className="text-xs text-slate-400 font-semibold tracking-wide">Planner generating execution steps...</span>
                        </div>
                      </div>
                    )}
                    <div ref={messagesEndRef} />
                  </div>

                  {/* Input Box */}
                  <div className="p-6 border-t border-white/5 bg-[#070912]/80 backdrop-blur-lg">
                    <form onSubmit={handleSendQuery} className="flex items-center space-x-3 max-w-5xl mx-auto">
                      <div className="relative flex-1">
                        <input 
                          type="text" 
                          value={queryText}
                          onChange={(e) => setQueryText(e.target.value)}
                          placeholder="Ask knowledge base, run analytics, run SQL queries..."
                          className="w-full bg-[#0d1021]/80 border border-white/5 focus:border-purple-500/30 rounded-2xl px-6 py-4.5 text-xs focus:outline-none focus:ring-1 focus:ring-purple-500/20 placeholder-slate-600 transition-all duration-300 text-slate-100 shadow-[inset_0_2px_4px_rgba(0,0,0,0.4)]"
                        />
                        <Sparkles className="absolute right-5 top-1/2 -translate-y-1/2 w-4 h-4 text-purple-500/50 pointer-events-none" />
                      </div>
                      <button 
                        type="submit"
                        disabled={isSending || !queryText.trim()}
                        className="p-4.5 bg-gradient-to-r from-purple-500 to-indigo-600 hover:from-purple-400 hover:to-indigo-500 rounded-2xl border border-purple-400/20 text-white transition-all duration-300 cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed hover:scale-[1.02] shadow-[0_4px_20px_rgba(139,92,246,0.2)]"
                      >
                        <Send className="w-4.5 h-4.5" />
                      </button>
                    </form>
                  </div>
                </div>

                {/* Source Citation Panel */}
                <AnimatePresence>
                  {selectedCitation && (
                    <motion.div 
                      initial={{ x: 320, opacity: 0 }}
                      animate={{ x: 0, opacity: 1 }}
                      exit={{ x: 320, opacity: 0 }}
                      className="w-96 border-l border-white/5 bg-[#080b16]/95 backdrop-blur-xl h-full p-6 flex flex-col z-20 shrink-0 shadow-2xl"
                    >
                      <div className="flex items-center justify-between pb-4 border-b border-white/5 mb-6">
                        <h3 className="font-bold text-xs text-purple-300 tracking-wider uppercase">Source Fragment</h3>
                        <button 
                          onClick={() => setSelectedCitation(null)}
                          className="text-[10px] font-bold text-slate-500 hover:text-slate-300 uppercase tracking-widest"
                        >
                          Close
                        </button>
                      </div>

                      <div className="space-y-5">
                        <div className="space-y-1.5">
                          <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest block">Document Reference ID</span>
                          <span className="text-xs font-mono text-slate-300 bg-white/5 px-2.5 py-1.5 rounded-lg border border-white/5 block truncate">{selectedCitation.document_id}</span>
                        </div>
                        <div className="space-y-1.5">
                          <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest block">Chunk Index</span>
                          <span className="text-xs text-slate-300 bg-white/5 px-2.5 py-1.5 rounded-lg border border-white/5 block">Chunk {selectedCitation.chunk_index}</span>
                        </div>
                        <div className="pt-4 border-t border-white/5 space-y-2.5">
                          <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest block">Extracted Context</span>
                          <div className="text-xs p-4 bg-[#05060d] border border-white/5 rounded-2xl text-slate-400 font-mono leading-relaxed max-h-[420px] overflow-y-auto shadow-inner">
                            {selectedCitation.content}
                          </div>
                        </div>
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </motion.div>
            )}

            {/* View: Knowledge Hub (Documents) */}
            {activeView === 'documents' && (
              <motion.div 
                key="documents-view"
                initial={{ opacity: 0, y: 15 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -15 }}
                transition={{ duration: 0.3 }}
                className="p-8 h-full overflow-y-auto space-y-8 scrollbar-thin"
              >
                {/* File Dropzone */}
                <div 
                  onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
                  onDragLeave={() => setIsDragging(false)}
                  onDrop={(e) => { e.preventDefault(); setIsDragging(false); if (e.dataTransfer.files[0]) handleUploadFile(e.dataTransfer.files[0]); }}
                  className={`p-10 border-2 border-dashed rounded-2xl flex flex-col items-center justify-center text-center transition-all duration-300 ${
                    isDragging 
                      ? 'border-purple-500 bg-purple-500/5' 
                      : 'border-white/5 bg-[#0b0e1b]/40 hover:border-white/10 hover:bg-[#0b0e1b]/60'
                  }`}
                >
                  <div className="p-4 bg-gradient-to-br from-purple-500/10 to-indigo-500/10 border border-purple-500/20 rounded-2xl text-purple-400 mb-4 shadow-[0_0_15px_rgba(168,85,247,0.15)]">
                    <Upload className="w-6 h-6" />
                  </div>
                  <h3 className="font-extrabold text-sm text-slate-200">Import Corporate Assets</h3>
                  <p className="text-[11px] text-slate-500 max-w-sm mt-2 leading-relaxed">
                    Supports PDF, DOCX, XLSX, PPTX, CSV, PNG. Uploaded files are chunked semantically and indexed in Qdrant collections.
                  </p>
                  
                  <label className="mt-5 px-5 py-2.5 bg-gradient-to-r from-purple-500 to-indigo-600 hover:from-purple-400 hover:to-indigo-500 rounded-xl text-xs font-bold border border-purple-400/20 cursor-pointer text-white shadow-lg hover:scale-[1.02] transition-all duration-300">
                    Browse Local File
                    <input 
                      type="file" 
                      className="hidden" 
                      onChange={(e) => { if (e.target.files?.[0]) handleUploadFile(e.target.files[0]); }} 
                    />
                  </label>

                  {uploadProgress !== null && (
                    <div className="w-64 mt-6 space-y-2">
                      <div className="flex items-center justify-between text-[10px]">
                        <span className="text-slate-400 font-bold uppercase tracking-wider">Vector indexing...</span>
                        <span className="text-purple-400 font-extrabold">{uploadProgress}%</span>
                      </div>
                      <div className="w-full bg-black/40 rounded-full h-1.5 overflow-hidden border border-white/5">
                        <div className="bg-gradient-to-r from-purple-500 to-indigo-500 h-1.5 transition-all duration-300" style={{ width: `${uploadProgress}%` }} />
                      </div>
                    </div>
                  )}
                </div>

                {/* Documents List */}
                <div className="space-y-4">
                  <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest block">Indexed Files</span>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {documents.map(doc => (
                      <div key={doc.id} className="p-5 bg-[#0f1324]/50 border border-white/5 rounded-2xl flex items-center justify-between shadow-lg relative group overflow-hidden">
                        <div className="absolute inset-0 bg-gradient-to-r from-purple-500/2 to-indigo-500/2 opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
                        <div className="flex items-center space-x-4 min-w-0 z-10">
                          <div className="p-3 bg-white/5 border border-white/5 rounded-xl text-purple-300 shrink-0">
                            <FileText className="w-5 h-5" />
                          </div>
                          <div className="min-w-0">
                            <h4 className="text-xs font-bold truncate text-slate-200">{doc.title}</h4>
                            <div className="flex items-center space-x-2 text-[10px] text-slate-500 mt-1">
                              <span>{(doc.file_size / (1024 * 1024)).toFixed(2)} MB</span>
                              <span>•</span>
                              <span className={`capitalize font-bold flex items-center space-x-1.5 ${doc.status === 'completed' ? 'text-emerald-400' : 'text-amber-500 animate-pulse'}`}>
                                {doc.status === 'completed' ? <CheckCircle2 className="w-3.5 h-3.5" /> : <Loader2 className="w-3.5 h-3.5 animate-spin" />}
                                <span>{doc.status}</span>
                              </span>
                            </div>
                          </div>
                        </div>
                        <button 
                          onClick={() => setDocuments(documents.filter(d => d.id !== doc.id))}
                          className="p-2 text-slate-500 hover:text-rose-500 hover:bg-rose-500/10 rounded-xl transition-all duration-300 border border-transparent hover:border-rose-500/10 z-10"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              </motion.div>
            )}

            {/* View: Admin */}
            {activeView === 'admin' && (
              <motion.div 
                key="admin-view"
                initial={{ opacity: 0, y: 15 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -15 }}
                transition={{ duration: 0.3 }}
                className="p-8 h-full overflow-y-auto space-y-8 scrollbar-thin"
              >
                {/* Stats Grid */}
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
                  
                  <div className="p-6 bg-[#0f1324]/50 border border-white/5 rounded-2xl space-y-3 shadow-lg relative overflow-hidden">
                    <div className="flex items-center justify-between">
                      <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest">Accumulated API Cost</span>
                      <Coins className="w-4 h-4 text-amber-500" />
                    </div>
                    <div>
                      <h3 className="text-2xl font-extrabold text-white tracking-wide">$0.184</h3>
                      <span className="text-[10px] text-slate-500 mt-1 block">Usage charges updated live</span>
                    </div>
                  </div>

                  <div className="p-6 bg-[#0f1324]/50 border border-white/5 rounded-2xl space-y-3 shadow-lg relative overflow-hidden">
                    <div className="flex items-center justify-between">
                      <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest">Vector Indexes</span>
                      <Database className="w-4 h-4 text-purple-400" />
                    </div>
                    <div>
                      <h3 className="text-2xl font-extrabold text-white tracking-wide">7.11 MB</h3>
                      <span className="text-[10px] text-slate-500 mt-1 block">4 files chunked & embedded</span>
                    </div>
                  </div>

                  <div className="p-6 bg-[#0f1324]/50 border border-white/5 rounded-2xl space-y-3 shadow-lg relative overflow-hidden">
                    <div className="flex items-center justify-between">
                      <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest">System Latency</span>
                      <Clock className="w-4 h-4 text-emerald-400" />
                    </div>
                    <div>
                      <h3 className="text-2xl font-extrabold text-white tracking-wide">960ms</h3>
                      <span className="text-[10px] text-slate-500 mt-1 block">Average agent execution time</span>
                    </div>
                  </div>

                  <div className="p-6 bg-[#0f1324]/50 border border-white/5 rounded-2xl space-y-3 shadow-lg relative overflow-hidden">
                    <div className="flex items-center justify-between">
                      <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest">Total Queries</span>
                      <Cpu className="w-4 h-4 text-blue-400" />
                    </div>
                    <div>
                      <h3 className="text-2xl font-extrabold text-white tracking-wide">3</h3>
                      <span className="text-[10px] text-slate-500 mt-1 block">Queries executed locally</span>
                    </div>
                  </div>

                </div>

                {/* Audit Logs Table */}
                <div className="space-y-4">
                  <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest block">Security Activity Log</span>
                  <div className="bg-[#0f1324]/40 border border-white/5 rounded-2xl overflow-hidden shadow-xl">
                    <div className="overflow-x-auto">
                      <table className="w-full text-left border-collapse text-[11px] font-medium">
                        <thead>
                          <tr className="border-b border-white/5 bg-slate-900/30 text-slate-400 font-bold uppercase tracking-wider">
                            <th className="p-4">Action</th>
                            <th className="p-4">Resource</th>
                            <th className="p-4">Details</th>
                            <th className="p-4">User</th>
                            <th className="p-4">Timestamp</th>
                          </tr>
                        </thead>
                        <tbody>
                          {auditLogs.map((log, idx) => (
                            <tr key={idx} className="border-b border-white/5 hover:bg-white/2 text-slate-300 transition-colors">
                              <td className="p-4 font-bold text-purple-400">{log.action}</td>
                              <td className="p-4 font-mono text-slate-400">{log.resource}</td>
                              <td className="p-4 max-w-sm truncate text-slate-400">{log.details}</td>
                              <td className="p-4">{log.user_name}</td>
                              <td className="p-4 text-slate-500">{new Date(log.created_at).toLocaleString()}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                </div>
              </motion.div>
            )}

          </AnimatePresence>
        </main>
      </div>
    </div>
  );
}