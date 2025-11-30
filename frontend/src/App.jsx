import React, { useState, useEffect } from 'react'
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate
} from 'react-router-dom'
import Dashboard from './components/Dashboard'
import ChatInterface from './components/ChatInterface'
import CallInterface from './components/CallInterface'
import DocumentProcessor from './components/DocumentProcessor'
import VoiceProcessor from './components/VoiceProcessor'
import Settings from './components/Settings'
import Header from './components/Header'
import Sidebar from './components/Sidebar'
import './index.css'

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [apiStatus, setApiStatus] = useState('checking')

  useEffect(() => {
    // Check API status
    const checkApiStatus = async () => {
      try {
        const response = await fetch('http://localhost:8000/api/v1/health')
        if (response.ok) {
          setApiStatus('connected')
        } else {
          setApiStatus('disconnected')
        }
      } catch (error) {
        setApiStatus('error')
      }
    }

    checkApiStatus()
    const interval = setInterval(checkApiStatus, 30000) // Check every 30 seconds

    return () => clearInterval(interval)
  }, [])

  if (apiStatus === 'error') {
    return (
      <div className="min-h-screen bg-gray-100 flex items-center justify-center">
        <div className="bg-white p-8 rounded-lg shadow-lg max-w-md text-center">
          <div className="text-red-500 text-6xl mb-4">⚠️</div>
          <h2 className="text-xl font-semibold text-gray-900 mb-2">API Connection Error</h2>
          <p className="text-gray-600 mb-4">
            Unable to connect to the Phone Assistant Agent API.
          </p>
          <p className="text-sm text-gray-500">
            Make sure the backend server is running on port 8000
          </p>
          <button
            onClick={() => window.location.reload()}
            className="mt-4 bg-blue-500 hover:bg-blue-600 text-white px-4 py-2 rounded"
          >
            Retry
          </button>
        </div>
      </div>
    )
  }

  return (
    <Router>
      <div className="min-h-screen bg-gray-100">
        <Header 
          sidebarOpen={sidebarOpen} 
          setSidebarOpen={setSidebarOpen}
          apiStatus={apiStatus}
        />
        
        <div className="flex">
          <Sidebar 
            sidebarOpen={sidebarOpen}
            setSidebarOpen={setSidebarOpen}
          />
          
          <main className="flex-1 p-6 ml-0 lg:ml-64">
            <Routes>
              <Route path="/" element={<Navigate to="/dashboard" replace />} />
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/chat" element={<ChatInterface />} />
              <Route path="/calls" element={<CallInterface />} />
              <Route path="/documents" element={<DocumentProcessor />} />
              <Route path="/voice" element={<VoiceProcessor />} />
              <Route path="/settings" element={<Settings />} />
            </Routes>
          </main>
        </div>
      </div>
    </Router>
  )
}

export default App