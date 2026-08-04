import React from 'react'
import ReactDOM from 'react-dom/client'
import './index.css'

declare global {
  interface Window {
    ENV?: {
      API_BASE_URL: string;
    };
  }
}

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <div className="flex items-center justify-center min-h-screen font-sans bg-background text-foreground">
      <div className="p-8 border border-border rounded-lg bg-black/20 backdrop-blur-md text-center">
        <h1 className="text-2xl font-bold mb-2 text-white">Agent Studio Console</h1>
        <p className="text-sm text-neutral-400">Workspace scaffolded successfully.</p>
      </div>
    </div>
  </React.StrictMode>,
)
