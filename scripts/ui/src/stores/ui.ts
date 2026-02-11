import { create } from 'zustand'

interface UIState {
  sidebarOpen: boolean
  selectedNodeId: string | null
  activeModal: string | null
  chatSessionId: string | null
  setSidebarOpen: (open: boolean) => void
  setSelectedNodeId: (id: string | null) => void
  setActiveModal: (modal: string | null) => void
  setChatSessionId: (id: string | null) => void
}

export const useUIStore = create<UIState>((set) => ({
  sidebarOpen: true,
  selectedNodeId: null,
  activeModal: null,
  chatSessionId: null,
  setSidebarOpen: (open) => set({ sidebarOpen: open }),
  setSelectedNodeId: (id) => set({ selectedNodeId: id }),
  setActiveModal: (modal) => set({ activeModal: modal }),
  setChatSessionId: (id) => set({ chatSessionId: id }),
}))
