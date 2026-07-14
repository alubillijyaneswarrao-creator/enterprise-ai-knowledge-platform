import { createSlice, PayloadAction } from '@reduxjs/toolkit';

interface Notification {
  id: string;
  type: 'info' | 'success' | 'warning' | 'error';
  title: string;
  message: string;
}

interface UIState {
  activeView: 'chat' | 'documents' | 'admin';
  isSidebarOpen: boolean;
  notifications: Notification[];
}

const initialState: UIState = {
  activeView: 'chat',
  isSidebarOpen: true,
  notifications: [],
};

export const uiSlice = createSlice({
  name: 'ui',
  initialState,
  reducers: {
    setActiveView: (state, action: PayloadAction<'chat' | 'documents' | 'admin'>) => {
      state.activeView = action.payload;
    },
    toggleSidebar: (state) => {
      state.isSidebarOpen = !state.isSidebarOpen;
    },
    addNotification: (state, action: PayloadAction<Omit<Notification, 'id'>>) => {
      const id = Math.random().toString(36).substring(7);
      state.notifications.push({ ...action.payload, id });
    },
    removeNotification: (state, action: PayloadAction<string>) => {
      state.notifications = state.notifications.filter(n => n.id !== action.payload);
    },
  },
});

export const { setActiveView, toggleSidebar, addNotification, removeNotification } = uiSlice.actions;

export default uiSlice.reducer;