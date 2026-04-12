import React, { useState, useEffect } from 'react'
import {
  Phone,
  PhoneIncoming,
  PhoneOutgoing,
  PhoneOff,
  Clock,
  User,
  MessageSquare,
  Volume2,
  VolumeX,
  Mic,
  MicOff,
  Settings,
  Plus
} from 'lucide-react'

const CallInterface = () => {
  const [activeCalls, setActiveCalls] = useState([])
  const [callHistory, setCallHistory] = useState([])
  const [selectedCall, setSelectedCall] = useState(null)
  const [isMuted, setIsMuted] = useState(false)
  const [isSpeakerOn, setIsSpeakerOn] = useState(false)

  useEffect(() => {
    // Fetch active calls and call history
    const fetchCallData = async () => {
      try {
        const response = await fetch('http://localhost:8000/api/v1/calls/active')
        if (response.ok) {
          const data = await response.json()
          setActiveCalls(Object.entries(data.active_calls || {}).map(([id, call]) => ({
            id,
            ...call
          })))
        }
      } catch (error) {
        console.error('Failed to fetch call data:', error)
      }
    }

    fetchCallData()
    const interval = setInterval(fetchCallData, 5000) // Refresh every 5 seconds

    return () => clearInterval(interval)
  }, [])

  const getStatusColor = (status) => {
    switch (status) {
      case 'incoming':
        return 'bg-yellow-100 text-yellow-800'
      case 'answering':
        return 'bg-blue-100 text-blue-800'
      case 'active':
        return 'bg-green-100 text-green-800'
      case 'holding':
        return 'bg-gray-100 text-gray-800'
      case 'ended':
        return 'bg-gray-100 text-gray-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  const formatDuration = (startTime) => {
    if (!startTime) return '00:00'
    const now = new Date()
    const start = new Date(startTime)
    const diff = Math.floor((now - start) / 1000)
    const minutes = Math.floor(diff / 60)
    const seconds = diff % 60
    return `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`
  }

  const simulateIncomingCall = () => {
    const newCall = {
      id: Date.now().toString(),
      caller_number: '+1-555-0123',
      context: 'general',
      status: 'incoming',
      start_time: new Date().toISOString(),
      last_activity: new Date().toISOString(),
      conversation_history: []
    }
    setActiveCalls(prev => [...prev, newCall])
  }

  const endCall = async (callId) => {
    try {
      await fetch(`http://localhost:8000/api/v1/calls/end/${callId}`, {
        method: 'POST'
      })
      setActiveCalls(prev => prev.filter(call => call.id !== callId))
      setSelectedCall(null)
    } catch (error) {
      console.error('Failed to end call:', error)
    }
  }

  const MockCallDetails = ({ call }) => (
    <div className="space-y-4">
      <div className="text-center">
        <div className="w-20 h-20 bg-blue-500 rounded-full flex items-center justify-center mx-auto mb-4">
          <User className="h-10 w-10 text-white" />
        </div>
        <h3 className="text-xl font-semibold text-gray-900">
          {call.caller_number}
        </h3>
        <p className="text-gray-600">General Inquiry</p>
        <div className="flex items-center justify-center space-x-2 mt-2">
          <Clock className="h-4 w-4 text-gray-500" />
          <span className="text-sm text-gray-500">
            {formatDuration(call.start_time)}
          </span>
        </div>
      </div>

      {/* Call controls */}
      <div className="flex justify-center space-x-4">
        <button
          onClick={() => setIsMuted(!isMuted)}
          className={`p-3 rounded-full ${
            isMuted ? 'bg-red-500 text-white' : 'bg-gray-200 text-gray-700'
          }`}
        >
          {isMuted ? <MicOff className="h-5 w-5" /> : <Mic className="h-5 w-5" />}
        </button>
        
        <button
          onClick={() => setIsSpeakerOn(!isSpeakerOn)}
          className={`p-3 rounded-full ${
            isSpeakerOn ? 'bg-blue-500 text-white' : 'bg-gray-200 text-gray-700'
          }`}
        >
          {isSpeakerOn ? <Volume2 className="h-5 w-5" /> : <VolumeX className="h-5 w-5" />}
        </button>
        
        <button
          onClick={() => endCall(call.id)}
          className="p-3 rounded-full bg-red-500 text-white hover:bg-red-600"
        >
          <PhoneOff className="h-5 w-5" />
        </button>
      </div>

      {/* Mock conversation */}
      <div className="bg-gray-50 p-4 rounded-lg">
        <h4 className="font-medium text-gray-900 mb-2">Conversation</h4>
        <div className="space-y-2 text-sm">
          <div className="bg-white p-2 rounded">
            <p><strong>Assistant:</strong> Hello! How can I help you today?</p>
            <span className="text-xs text-gray-500">00:15</span>
          </div>
          <div className="bg-white p-2 rounded">
            <p><strong>Caller:</strong> I'd like to schedule a meeting for next week.</p>
            <span className="text-xs text-gray-500">00:23</span>
          </div>
        </div>
      </div>
    </div>
  )

  return (
    <div className="h-full flex">
      {/* Active Calls Panel */}
      <div className="w-1/3 bg-white border-r border-gray-200 flex flex-col">
        <div className="p-4 border-b border-gray-200">
          <div className="flex justify-between items-center">
            <h2 className="text-lg font-semibold text-gray-900">Active Calls</h2>
            <button
              onClick={simulateIncomingCall}
              className="btn-primary text-sm"
            >
              <Plus className="h-4 w-4 mr-1" />
              Simulate Call
            </button>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto">
          {activeCalls.length === 0 ? (
            <div className="p-4 text-center text-gray-500">
              <Phone className="h-12 w-12 mx-auto mb-4 text-gray-300" />
              <p>No active calls</p>
              <p className="text-sm">Incoming calls will appear here</p>
            </div>
          ) : (
            <div className="space-y-2 p-4">
              {activeCalls.map((call) => (
                <div
                  key={call.id}
                  onClick={() => setSelectedCall(call)}
                  className={`p-3 rounded-lg border cursor-pointer transition-colors ${
                    selectedCall?.id === call.id
                      ? 'border-blue-500 bg-blue-50'
                      : 'border-gray-200 hover:bg-gray-50'
                  }`}
                >
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <h4 className="font-medium text-gray-900">
                        {call.caller_number}
                      </h4>
                      <p className="text-sm text-gray-600 capitalize">
                        {call.context.replace('_', ' ')}
                      </p>
                      <div className="flex items-center mt-2">
                        <Clock className="h-3 w-3 text-gray-400 mr-1" />
                        <span className="text-xs text-gray-500">
                          {formatDuration(call.start_time)}
                        </span>
                      </div>
                    </div>
                    <div className={`px-2 py-1 rounded-full text-xs ${getStatusColor(call.status)}`}>
                      {call.status}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Call Details Panel */}
      <div className="flex-1 bg-gray-50">
        {selectedCall ? (
          <div className="h-full p-6">
            <MockCallDetails call={selectedCall} />
          </div>
        ) : (
          <div className="h-full flex items-center justify-center">
            <div className="text-center">
              <Phone className="h-24 w-24 mx-auto mb-4 text-gray-300" />
              <h3 className="text-xl font-semibold text-gray-900 mb-2">No Call Selected</h3>
              <p className="text-gray-600">Select an active call to view details</p>
            </div>
          </div>
        )}
      </div>

      {/* Statistics Panel */}
      <div className="w-80 bg-white border-l border-gray-200 flex flex-col">
        <div className="p-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">Call Statistics</h3>
        </div>

        <div className="p-4 space-y-4">
          <div className="bg-gray-50 p-4 rounded-lg">
            <h4 className="font-medium text-gray-900 mb-2">Today's Stats</h4>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-600">Total Calls</span>
                <span className="font-medium">24</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Answered</span>
                <span className="font-medium">22</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Missed</span>
                <span className="font-medium">2</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Avg Duration</span>
                <span className="font-medium">3:45</span>
              </div>
            </div>
          </div>

          <div className="bg-gray-50 p-4 rounded-lg">
            <h4 className="font-medium text-gray-900 mb-2">Context Breakdown</h4>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-600">General</span>
                <span className="font-medium">12</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Meeting Request</span>
                <span className="font-medium">8</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Interview</span>
                <span className="font-medium">3</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Booking</span>
                <span className="font-medium">1</span>
              </div>
            </div>
          </div>

          <div className="bg-gray-50 p-4 rounded-lg">
            <h4 className="font-medium text-gray-900 mb-2">Response Metrics</h4>
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Avg Response Time</span>
                <span className="font-medium">1.2s</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div className="bg-green-600 h-2 rounded-full" style={{ width: '95%' }}></div>
              </div>
              
              <div className="flex justify-between text-sm mt-2">
                <span className="text-gray-600">Success Rate</span>
                <span className="font-medium">95%</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div className="bg-blue-600 h-2 rounded-full" style={{ width: '95%' }}></div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default CallInterface