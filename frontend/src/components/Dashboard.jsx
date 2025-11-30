import React, { useState, useEffect } from 'react'
import {
  Phone,
  MessageCircle,
  FileText,
  Mic,
  TrendingUp,
  Clock,
  Users,
  Calendar
} from 'lucide-react'

const Dashboard = () => {
  const [stats, setStats] = useState({
    active_calls: 0,
    total_calls_today: 0,
    documents_processed: 0,
    ai_interactions: 0,
    response_time: 0,
    success_rate: 0
  })
  const [recentActivity, setRecentActivity] = useState([])

  useEffect(() => {
    // Fetch dashboard data
    const fetchDashboardData = async () => {
      try {
        // Fetch call statistics
        const callStatsResponse = await fetch('http://localhost:8000/api/v1/calls/stats')
        if (callStatsResponse.ok) {
          const callStats = await callStatsResponse.json()
          setStats(prev => ({
            ...prev,
            active_calls: callStats.active_calls || 0,
            total_calls_today: callStats.total_calls_today || 0
          }))
        }

        // Simulate other stats (in real implementation, these would come from APIs)
        setStats(prev => ({
          ...prev,
          documents_processed: 24,
          ai_interactions: 156,
          response_time: 1.2,
          success_rate: 94.5
        }))

        // Simulate recent activity
        setRecentActivity([
          {
            id: 1,
            type: 'call',
            description: 'Incoming call from John Doe',
            time: '2 minutes ago',
            status: 'completed'
          },
          {
            id: 2,
            type: 'document',
            description: 'Resume processed for Sarah Johnson',
            time: '5 minutes ago',
            status: 'completed'
          },
          {
            id: 3,
            type: 'chat',
            description: 'AI chat with customer support inquiry',
            time: '12 minutes ago',
            status: 'completed'
          },
          {
            id: 4,
            type: 'booking',
            description: 'Flight booking request from Mike Smith',
            time: '18 minutes ago',
            status: 'pending'
          }
        ])

      } catch (error) {
        console.error('Failed to fetch dashboard data:', error)
      }
    }

    fetchDashboardData()
    const interval = setInterval(fetchDashboardData, 30000) // Refresh every 30 seconds

    return () => clearInterval(interval)
  }, [])

  const getActivityIcon = (type) => {
    switch (type) {
      case 'call':
        return <Phone className="h-4 w-4" />
      case 'document':
        return <FileText className="h-4 w-4" />
      case 'chat':
        return <MessageCircle className="h-4 w-4" />
      case 'booking':
        return <Calendar className="h-4 w-4" />
      default:
        return <Clock className="h-4 w-4" />
    }
  }

  const getActivityColor = (status) => {
    switch (status) {
      case 'completed':
        return 'text-green-600 bg-green-100'
      case 'pending':
        return 'text-yellow-600 bg-yellow-100'
      case 'error':
        return 'text-red-600 bg-red-100'
      default:
        return 'text-gray-600 bg-gray-100'
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600">Welcome to your Phone Assistant Agent dashboard</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200 card-hover">
          <div className="flex items-center">
            <div className="p-2 bg-blue-100 rounded-lg">
              <Phone className="h-6 w-6 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Active Calls</p>
              <p className="text-2xl font-bold text-gray-900">{stats.active_calls}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200 card-hover">
          <div className="flex items-center">
            <div className="p-2 bg-green-100 rounded-lg">
              <TrendingUp className="h-6 w-6 text-green-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Today's Calls</p>
              <p className="text-2xl font-bold text-gray-900">{stats.total_calls_today}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200 card-hover">
          <div className="flex items-center">
            <div className="p-2 bg-purple-100 rounded-lg">
              <FileText className="h-6 w-6 text-purple-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Documents Processed</p>
              <p className="text-2xl font-bold text-gray-900">{stats.documents_processed}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200 card-hover">
          <div className="flex items-center">
            <div className="p-2 bg-orange-100 rounded-lg">
              <MessageCircle className="h-6 w-6 text-orange-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">AI Interactions</p>
              <p className="text-2xl font-bold text-gray-900">{stats.ai_interactions}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Performance Metrics */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Performance Metrics</h3>
          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-600">Average Response Time</span>
              <span className="text-sm font-medium text-gray-900">{stats.response_time}s</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className="bg-blue-600 h-2 rounded-full" 
                style={{ width: `${Math.min((stats.response_time / 3) * 100, 100)}%` }}
              ></div>
            </div>
            
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-600">Success Rate</span>
              <span className="text-sm font-medium text-gray-900">{stats.success_rate}%</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className="bg-green-600 h-2 rounded-full" 
                style={{ width: `${stats.success_rate}%` }}
              ></div>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Activity</h3>
          <div className="space-y-3">
            {recentActivity.map((activity) => (
              <div key={activity.id} className="flex items-center space-x-3">
                <div className={`p-1 rounded-full ${getActivityColor(activity.status)}`}>
                  {getActivityIcon(activity.type)}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm text-gray-900 truncate">{activity.description}</p>
                  <p className="text-xs text-gray-500">{activity.time}</p>
                </div>
                <div className={`px-2 py-1 text-xs rounded-full ${getActivityColor(activity.status)}`}>
                  {activity.status}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <button className="btn-primary flex items-center justify-center space-x-2 py-3">
            <MessageCircle className="h-5 w-5" />
            <span>Start AI Chat</span>
          </button>
          
          <button className="btn-secondary flex items-center justify-center space-x-2 py-3">
            <Phone className="h-5 w-5" />
            <span>View Calls</span>
          </button>
          
          <button className="btn-secondary flex items-center justify-center space-x-2 py-3">
            <FileText className="h-5 w-5" />
            <span>Process Document</span>
          </button>
          
          <button className="btn-secondary flex items-center justify-center space-x-2 py-3">
            <Mic className="h-5 w-5" />
            <span>Voice Tools</span>
          </button>
        </div>
      </div>
    </div>
  )
}

export default Dashboard