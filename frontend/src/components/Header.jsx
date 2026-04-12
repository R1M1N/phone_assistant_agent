import React from 'react'
import { Phone, Menu, Wifi, WifiOff, AlertCircle } from 'lucide-react'

const Header = ({ sidebarOpen, setSidebarOpen, apiStatus }) => {
  const getStatusIcon = () => {
    switch (apiStatus) {
      case 'connected':
        return <Wifi className="h-5 w-5 text-green-500" />
      case 'disconnected':
        return <WifiOff className="h-5 w-5 text-red-500" />
      case 'error':
        return <AlertCircle className="h-5 w-5 text-red-500" />
      default:
        return <div className="spinner h-5 w-5" />
    }
  }

  const getStatusText = () => {
    switch (apiStatus) {
      case 'connected':
        return 'Connected'
      case 'disconnected':
        return 'Disconnected'
      case 'error':
        return 'Error'
      default:
        return 'Connecting...'
    }
  }

  return (
    <header className="bg-white shadow-sm border-b border-gray-200 fixed w-full top-0 z-40">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          {/* Left section */}
          <div className="flex items-center">
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="p-2 rounded-md text-gray-600 hover:text-gray-900 hover:bg-gray-100 lg:hidden"
            >
              <Menu className="h-6 w-6" />
            </button>
            
            <div className="flex items-center ml-4 lg:ml-0">
              <Phone className="h-8 w-8 text-blue-500 mr-3" />
              <div>
                <h1 className="text-xl font-semibold text-gray-900">
                  Phone Assistant Agent
                </h1>
                <p className="text-sm text-gray-500">Intelligent Call Management</p>
              </div>
            </div>
          </div>

          {/* Right section */}
          <div className="flex items-center space-x-4">
            {/* API Status */}
            <div className="flex items-center space-x-2">
              {getStatusIcon()}
              <span className="text-sm text-gray-600 hidden sm:inline">
                API: {getStatusText()}
              </span>
            </div>

            {/* Current time */}
            <div className="text-sm text-gray-600 hidden md:block">
              {new Date().toLocaleTimeString()}
            </div>

            {/* Notification bell (placeholder) */}
            <button className="p-2 rounded-full text-gray-600 hover:text-gray-900 hover:bg-gray-100">
              <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 17h5l-5 5-5-5h5V7h5a2 2 0 012 2v6a2 2 0 01-2 2z" />
              </svg>
            </button>

            {/* User profile (placeholder) */}
            <div className="h-8 w-8 bg-blue-500 rounded-full flex items-center justify-center">
              <span className="text-white text-sm font-medium">A</span>
            </div>
          </div>
        </div>
      </div>
    </header>
  )
}

export default Header