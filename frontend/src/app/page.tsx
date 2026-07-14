'use client';

import React, { useState, useEffect, useRef } from 'react';
import { 
  MessageSquare, FileText, BarChart3, Upload, Trash2, 
  Send, Bot, ChevronRight, ShieldCheck, Database, Cpu, 
  Clock, Coins, User as UserIcon, AlertCircle, RefreshCw,
  LogOut, Settings
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const MOCK_CONVERSATIONS = [
  { id: '1', title: 'Q3 Financial Margins', created_at: '2026-07-14T12:00:00Z', updated_at: '2026-07-14T12:00:00Z' },
  { id: '2', title: 'Database SQL Querying Helper', created_at: '2026-07-13T10:30:00Z', updated_at: '2026-07-13T10:30:00Z' },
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
  { id: 'a1', action: 'USER_LOGIN', resource: 'auth/login', details: 'Successful JWT authentication for user jdoe@enterprise.com', created_at: '2026-07-14T15:10:00Z', user_name: 'Jane Doe' },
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

  const handleDeleteDocument = (id: string) => {
    setDocuments(documents.filter(d => d.id !== id));
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[#0a0d18] text-slate-100 relative">
      {}
      <div className="absolute top-[-20%] left-[-10%] w-[60%] h-[60%] gradient-glow rounded-full pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[50%] h-[50%] gradient-glow rounded-full pointer-events-none" />

      {}
      <div className="w-80 h-full glass-panel border-r border-slate-800 flex flex-col z-10">
        <div className="p-6 border-b border-slate-800 flex items-center space-x-3">
          <div className="p-2.5 bg-purple-600/30 border border-purple-500/40 rounded-xl">
            <Bot className="w-6 h-6 text-purple-400" />
          </div>
          <div>
            <h1 className="text-md font-bold tracking-wide">Enterprise AI</h1>
            <span className="text-xs text-purple-400 font-semibold tracking-wider uppercase">Knowledge Engine</span>
          </div>
        </div>

        {}
        <div className="px-4 py-6 space-y-1">
          <button 
            onClick={() => setActiveView('chat')}
            className={`w-full flex items-center space-x-3 px-4 py-3 rounded-xl transition-all ${activeView === 'chat' ? 'bg-purple-600/25 border border-purple-500/30 text-white' : 'text-slate-400 hover:bg-slate-800/40 hover:text-white'}`}
          >
            <MessageSquare className="w-5 h-5" />
            <span className="font-medium text-sm">Agent Workspace</span>
          </button>
          <button 
            onClick={() => setActiveView('documents')}
            className={`w-full flex items-center space-x-3 px-4 py-3 rounded-xl transition-all ${activeView === 'documents' ? 'bg-purple-600/25 border border-purple-500/30 text-white' : 'text-slate-400 hover:bg-slate-800/40 hover:text-white'}`}
          >
            <FileText className="w-5 h-5" />
            <span className="font-medium text-sm">Knowledge Hub</span>
          </button>
          <button 
            onClick={() => setActiveView('admin')}
            className={`w-full flex items-center space-x-3 px-4 py-3 rounded-xl transition-all ${activeView === 'admin' ? 'bg-purple-600/25 border border-purple-500/30 text-white' : 'text-slate-400 hover:bg-slate-800/40 hover:text-white'}`}
          >
            <BarChart3 className="w-5 h-5" />
            <span className="font-medium text-sm">Admin Control</span>
          </button>
        </div>

        {}
        {activeView === 'chat' && (
          <div className="flex-1 flex flex-col min-h-0 border-t border-slate-800">
            <div className="p-4 flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Chat Threads</span>
              <button 
                onClick={handleCreateChat}
                className="text-xs px-2 py-1 bg-purple-600/20 hover:bg-purple-600/40 border border-purple-500/30 rounded-lg text-purple-300 font-semibold"
              >
                + New
              </button>
            </div>
            <div className="flex-1 overflow-y-auto px-2 space-y-1">
              {conversations.map(conv => (
                <button
                  key={conv.id}
                  onClick={() => setActiveConvId(conv.id)}
                  className={`w-full text-left px-3 py-2.5 rounded-lg text-sm transition-all flex items-center space-x-2.5 ${activeConvId === conv.id ? 'bg-slate-800/60 text-purple-300 border-l-2 border-purple-500' : 'text-slate-400 hover:bg-slate-800/30 hover:text-slate-200'}`}
                >
                  <MessageSquare className="w-4 h-4 opacity-75 shrink-0" />
                  <span className="truncate">{conv.title}</span>
                </button>
              ))}
            </div>
          </div>
        )}

        <div className="p-4 border-t border-slate-800 flex items-center justify-between text-xs text-slate-500">
          <div className="flex items-center space-x-2">
            <div className="w-2.5 h-2.5 bg-emerald-500 rounded-full animate-pulse" />
            <span className="font-medium">Active Session</span>
          </div>
          <span>v1.0.0</span>
        </div>
      </div>

      {}
      <div className="flex-1 h-full flex flex-col z-10 min-w-0">
        
        {}
        <header className="h-20 border-b border-slate-800 glass-panel flex items-center justify-between px-8">
          <div className="flex items-center space-x-2">
            <span className="text-sm text-slate-500 font-medium">Enterprise Workspace</span>
            <ChevronRight className="w-4 h-4 text-slate-600" />
            <span className="text-sm font-semibold capitalize text-purple-300 tracking-wide">{activeView} Workspace</span>
          </div>
          <div className="flex items-center space-x-4">
            <div className="p-1 bg-slate-800 rounded-full px-3 py-1 text-xs border border-slate-700/60 flex items-center space-x-1.5 text-slate-400">
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-500" />
              <span className="font-semibold text-slate-300">Staff Engineer</span>
            </div>
            <button className="p-2 bg-slate-800 hover:bg-slate-700 border border-slate-700/80 rounded-lg text-slate-400 hover:text-slate-100 transition-colors">
              <LogOut className="w-4.5 h-4.5" />
            </button>
          </div>
        </header>

        {}
        <main className="flex-1 overflow-hidden relative">
          
          {}
          {activeView === 'chat' && (
            <div className="h-full flex w-full">
              {}
              <div className="flex-1 flex flex-col h-full bg-slate-950/20">
                
                {}
                <div className="flex-1 overflow-y-auto p-8 space-y-6">
                  {messages.length === 0 ? (
                    <div className="h-full flex flex-col items-center justify-center text-center space-y-4">
                      <div className="p-4 bg-purple-600/10 border border-purple-500/20 rounded-full text-purple-400">
                        <Bot className="w-10 h-10" />
                      </div>
                      <div className="max-w-md">
                        <h2 className="text-lg font-bold">Ask the Enterprise multi-agent engine</h2>
                        <p className="text-sm text-slate-500 mt-2">
                          Ask queries containing keywords like **calculate profit variance** to run Python sandbox, or **query database** for Postgres analytics, or search your PDF files.
                        </p>
                      </div>
                    </div>
                  ) : (
                    messages.map((msg, i) => (
                      <div 
                        key={msg.id || i}
                        className={`flex ${msg.sender === 'user' ? 'justify-end' : 'justify-start'}`}
                      >
                        <div className={`max-w-2xl rounded-2xl p-5 border ${msg.sender === 'user' ? 'bg-purple-600/20 border-purple-500/40 text-slate-100 rounded-tr-none' : 'bg-slate-900/60 border-slate-800 text-slate-200 rounded-tl-none'} shadow-lg`}>
                          <div className="flex items-center justify-between mb-3 text-xs text-slate-500">
                            <span className="font-semibold flex items-center space-x-1">
                              {msg.sender === 'user' ? <UserIcon className="w-3.5 h-3.5" /> : <Bot className="w-3.5 h-3.5 text-purple-400" />}
                              <span>{msg.sender === 'user' ? 'You' : 'Assistant Coordinator'}</span>
                            </span>
                            {msg.latency_ms && (
                              <span className="flex items-center space-x-1 text-slate-600 font-medium">
                                <Clock className="w-3 h-3" />
                                <span>{msg.latency_ms}ms</span>
                              </span>
                            )}
                          </div>
                          
                          {}
                          <div className="prose prose-invert text-sm leading-relaxed space-y-2 whitespace-pre-wrap">
                            {msg.content}
                          </div>

                          {}
                          {msg.citations && msg.citations.length > 0 && (
                            <div className="mt-4 pt-3 border-t border-slate-800/80">
                              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block mb-2">Sources Referenced:</span>
                              <div className="flex flex-wrap gap-2">
                                {msg.citations.map((cit: any) => (
                                  <button
                                    key={cit.source_index}
                                    onClick={() => setSelectedCitation(cit)}
                                    className="text-xs px-2.5 py-1 bg-slate-800 hover:bg-purple-600/30 border border-slate-700 hover:border-purple-500/50 rounded-lg text-purple-400 font-medium transition-all"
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
                      <div className="bg-slate-900/40 border border-slate-800 rounded-2xl p-5 shadow-lg flex items-center space-x-3">
                        <RefreshCw className="w-4 h-4 text-purple-400 animate-spin" />
                        <span className="text-sm text-slate-400">Coordinating multi-agent reasoning loop...</span>
                      </div>
                    </div>
                  )}
                  <div ref={messagesEndRef} />
                </div>

                {}
                <div className="p-6 border-t border-slate-800 glass-panel">
                  <form onSubmit={handleSendQuery} className="flex items-center space-x-3 relative">
                    <input 
                      type="text" 
                      value={queryText}
                      onChange={(e) => setQueryText(e.target.value)}
                      placeholder="Ask documents, calculate variances, generate code..."
                      className="flex-1 bg-slate-900/80 border border-slate-800 focus:border-purple-500/50 rounded-xl px-5 py-4 text-sm focus:outline-none focus:ring-1 focus:ring-purple-500/40 placeholder-slate-600 transition-all text-slate-100"
                    />
                    <button 
                      type="submit"
                      disabled={isSending}
                      className="p-4 bg-purple-600 hover:bg-purple-500 rounded-xl border border-purple-500/40 text-white transition-colors cursor-pointer disabled:opacity-50 shrink-0"
                    >
                      <Send className="w-5 h-5" />
                    </button>
                  </form>
                </div>
              </div>

              {}
              <AnimatePresence>
                {selectedCitation && (
                  <motion.div 
                    initial={{ x: 300, opacity: 0 }}
                    animate={{ x: 0, opacity: 1 }}
                    exit={{ x: 300, opacity: 0 }}
                    className="w-96 border-l border-slate-800 bg-[#0d101e] h-full p-6 flex flex-col z-20 shrink-0 overflow-y-auto"
                  >
                    <div className="flex items-center justify-between pb-4 border-b border-slate-800 mb-6">
                      <h3 className="font-bold text-sm text-purple-300">Document Chunk Details</h3>
                      <button 
                        onClick={() => setSelectedCitation(null)}
                        className="text-xs text-slate-500 hover:text-slate-200"
                      >
                        Close
                      </button>
                    </div>

                    <div className="space-y-4">
                      <div>
                        <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">Document Reference ID</span>
                        <span className="text-sm font-mono text-slate-300">{selectedCitation.document_id}</span>
                      </div>
                      <div>
                        <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block">Chunk Location</span>
                        <span className="text-sm text-slate-300">Index {selectedCitation.chunk_index}</span>
                      </div>
                      <div className="pt-4 border-t border-slate-800/80">
                        <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider block mb-2">Chunk Text Fragment</span>
                        <div className="text-xs p-3.5 bg-slate-900 border border-slate-800 rounded-lg text-slate-400 font-mono leading-relaxed max-h-96 overflow-y-auto">
                          {selectedCitation.content}
                        </div>
                      </div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          )}

          {}
          {activeView === 'documents' && (
            <div className="p-8 h-full overflow-y-auto space-y-8">
              
              {}
              <div 
                onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
                onDragLeave={() => setIsDragging(false)}
                onDrop={(e) => { e.preventDefault(); setIsDragging(false); if (e.dataTransfer.files[0]) handleUploadFile(e.dataTransfer.files[0]); }}
                className={`p-10 border-2 border-dashed rounded-2xl flex flex-col items-center justify-center text-center transition-all ${isDragging ? 'border-purple-500 bg-purple-500/10' : 'border-slate-800 bg-slate-900/20 hover:border-slate-700'}`}
              >
                <div className="p-4 bg-purple-600/10 rounded-full text-purple-400 mb-4">
                  <Upload className="w-8 h-8" />
                </div>
                <h3 className="font-bold">Upload enterprise files</h3>
                <p className="text-xs text-slate-500 max-w-sm mt-2">
                  Supports PDF, DOCX, XLSX, PPTX, CSV, PNG, JPG. Files are parsed, semantically chunked, and embedded into Qdrant collection automatically.
                </p>
                <label className="mt-4 px-4 py-2 bg-purple-600 hover:bg-purple-500 rounded-lg text-xs font-bold border border-purple-500/40 cursor-pointer text-white">
                  Browse Files
                  <input 
                    type="file" 
                    className="hidden" 
                    onChange={(e) => { if (e.target.files?.[0]) handleUploadFile(e.target.files[0]); }} 
                  />
                </label>

                {uploadProgress !== null && (
                  <div className="w-64 mt-6 space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-slate-400 font-semibold">Indexing document...</span>
                      <span className="text-purple-400 font-bold">{uploadProgress}%</span>
                    </div>
                    <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
                      <div className="bg-purple-500 h-1.5 transition-all duration-300" style={{ width: `${uploadProgress}%` }} />
                    </div>
                  </div>
                )}
              </div>

              {}
              <div className="space-y-4">
                <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">Indexed Materials</span>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {documents.map(doc => (
                    <div key={doc.id} className="p-5 glass-card rounded-2xl flex items-center justify-between">
                      <div className="flex items-center space-x-4 min-w-0">
                        <div className="p-3 bg-slate-800/80 border border-slate-700/60 rounded-xl text-slate-300 shrink-0">
                          <FileText className="w-6 h-6" />
                        </div>
                        <div className="min-w-0">
                          <h4 className="text-sm font-bold truncate text-slate-200">{doc.title}</h4>
                          <div className="flex items-center space-x-2 text-xs text-slate-500 mt-1">
                            <span>{roundMb(doc.file_size)} MB</span>
                            <span>•</span>
                            <span className={`capitalize font-semibold ${doc.status === 'completed' ? 'text-emerald-500' : 'text-amber-500 animate-pulse'}`}>
                              {doc.status}
                            </span>
                          </div>
                        </div>
                      </div>
                      <button 
                        onClick={() => handleDeleteDocument(doc.id)}
                        className="p-2 text-slate-500 hover:text-rose-500 hover:bg-rose-500/10 rounded-lg transition-colors border border-transparent hover:border-rose-500/20"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  ))}
                </div>
              </div>

            </div>
          )}

          {}
          {activeView === 'admin' && (
            <div className="p-8 h-full overflow-y-auto space-y-8">
              
              {}
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
                
                <div className="p-6 glass-card rounded-2xl space-y-3 relative overflow-hidden">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Estimated Cost</span>
                    <Coins className="w-5 h-5 text-amber-500" />
                  </div>
                  <div>
                    <h3 className="text-2xl font-bold text-slate-100">$0.184</h3>
                    <span className="text-xs text-slate-500 mt-1 block">Accumulated API costs</span>
                  </div>
                </div>

                <div className="p-6 glass-card rounded-2xl space-y-3 relative overflow-hidden">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Total Storage</span>
                    <Database className="w-5 h-5 text-purple-500" />
                  </div>
                  <div>
                    <h3 className="text-2xl font-bold text-slate-100">7.11 MB</h3>
                    <span className="text-xs text-slate-500 mt-1 block">4 files ingested</span>
                  </div>
                </div>

                <div className="p-6 glass-card rounded-2xl space-y-3 relative overflow-hidden">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Avg Latency</span>
                    <Clock className="w-5 h-5 text-emerald-500" />
                  </div>
                  <div>
                    <h3 className="text-2xl font-bold text-slate-100">960ms</h3>
                    <span className="text-xs text-slate-500 mt-1 block">Reasoning execution speed</span>
                  </div>
                </div>

                <div className="p-6 glass-card rounded-2xl space-y-3 relative overflow-hidden">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Queries Count</span>
                    <Cpu className="w-5 h-5 text-blue-500" />
                  </div>
                  <div>
                    <h3 className="text-2xl font-bold text-slate-100">3</h3>
                    <span className="text-xs text-slate-500 mt-1 block">Queries executed</span>
                  </div>
                </div>

              </div>

              {}
              <div className="space-y-4">
                <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">Security Audit Trails</span>
                <div className="glass-panel border border-slate-800 rounded-2xl overflow-hidden">
                  <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse text-xs">
                      <thead>
                        <tr className="border-b border-slate-800 bg-slate-900/30 text-slate-400 font-semibold">
                          <th className="p-4">Action</th>
                          <th className="p-4">Resource</th>
                          <th className="p-4">Details</th>
                          <th className="p-4">User</th>
                          <th className="p-4">Timestamp</th>
                        </tr>
                      </thead>
                      <tbody>
                        {auditLogs.map((log, idx) => (
                          <tr key={idx} className="border-b border-slate-800/60 hover:bg-slate-800/10 text-slate-300">
                            <td className="p-4 font-bold text-purple-400">{log.action}</td>
                            <td className="p-4 font-mono text-slate-400">{log.resource}</td>
                            <td className="p-4 max-w-sm truncate">{log.details}</td>
                            <td className="p-4">{log.user_name}</td>
                            <td className="p-4 text-slate-500">{new Date(log.created_at).toLocaleString()}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>

            </div>
          )}

        </main>
      </div>
    </div>
  );
}

function roundMb(bytes: number) {
  return (bytes / (1024 * 1024)).toFixed(2);
}