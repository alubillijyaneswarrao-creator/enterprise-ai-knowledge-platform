import { createSlice, PayloadAction } from '@reduxjs/toolkit';

interface Message {
  id: string;
  sender: 'user' | 'assistant';
  content: string;
  citations?: any[];
  latency_ms?: number;
  created_at?: string;
}

interface Conversation {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

interface ChatState {
  conversations: Conversation[];
  activeConversationId: string | null;
  messages: Message[];
  isLoadingMessages: boolean;
  isSendingQuery: boolean;
  selectedCitation: any | null;
}

const initialState: ChatState = {
  conversations: [],
  activeConversationId: null,
  messages: [],
  isLoadingMessages: false,
  isSendingQuery: false,
  selectedCitation: null,
};

export const chatSlice = createSlice({
  name: 'chat',
  initialState,
  reducers: {
    setConversations: (state, action: PayloadAction<Conversation[]>) => {
      state.conversations = action.payload;
    },
    addConversation: (state, action: PayloadAction<Conversation>) => {
      state.conversations.unshift(action.payload);
      state.activeConversationId = action.payload.id;
      state.messages = [];
    },
    setActiveConversationId: (state, action: PayloadAction<string | null>) => {
      state.activeConversationId = action.payload;
      if (action.payload === null) {
        state.messages = [];
      }
    },
    setMessages: (state, action: PayloadAction<Message[]>) => {
      state.messages = action.payload;
    },
    addMessage: (state, action: PayloadAction<Message>) => {
      state.messages.push(action.payload);
    },
    setLoadingMessages: (state, action: PayloadAction<boolean>) => {
      state.isLoadingMessages = action.payload;
    },
    setSendingQuery: (state, action: PayloadAction<boolean>) => {
      state.isSendingQuery = action.payload;
    },
    setSelectedCitation: (state, action: PayloadAction<any | null>) => {
      state.selectedCitation = action.payload;
    },
  },
});

export const {
  setConversations,
  addConversation,
  setActiveConversationId,
  setMessages,
  addMessage,
  setLoadingMessages,
  setSendingQuery,
  setSelectedCitation,
} = chatSlice.actions;

export default chatSlice.reducer;