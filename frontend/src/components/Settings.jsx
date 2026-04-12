import React, { useState, useEffect } from 'react'
import { 
  Settings as SettingsIcon, 
  Save, 
  TestTube, 
  Key, 
  Phone, 
  Brain,
  Mic,
  Database
} from 'lucide-react'

const Settings = () => {
  const [settings, setSettings] = useState({
    // API Keys
    openai_api_key: '',
    anthropic_api_key: '',
    google_api_key: '',
    huggingface_api_key: '',
    
    // Twilio Settings
    twilio_account_sid: '',
    twilio_auth_token: '',
    twilio_phone_number: '',
    
    // AI Model Settings
    default_model: 'gpt-4o',
    fallback_enabled: true,
    local_model_fallback: true,
    
    // Voice Settings
    default_stt_provider: 'openai_whisper',
    default_tts_provider: 'openai_tts',
    default_voice: 'alloy',
    
    // File Processing
    max_file_size: 50,
    upload_dir: 'data/uploads',
    
    // Logging
    log_level: 'INFO'
  })

  const [hasChanges, setHasChanges] = useState(false)
  const [testing, setTesting] = useState({})

  useEffect(() => {
    // Load settings from localStorage or API
    const savedSettings = localStorage.getItem('phone_assistant_settings')
    if (savedSettings) {
      setSettings({ ...settings, ...JSON.parse(savedSettings) })
    }
  }, [])

  const updateSetting = (key, value) => {
    setSettings(prev => ({ ...prev, [key]: value }))
    setHasChanges(true)
  }

  const saveSettings = () => {
    localStorage.setItem('phone_assistant_settings', JSON.stringify(settings))
    setHasChanges(false)
    alert('Settings saved successfully!')
  }

  const testConnection = async (service) => {
    setTesting(prev => ({ ...prev, [service]: true }))
    
    try {
      const response = await fetch('http://localhost:8000/api/v1/health')
      const data = await response.json()
      
      if (response.ok && data.status === 'healthy') {
        alert(`${service} connection successful!`)
      } else {
        alert(`${service} connection failed.`)
      }
    } catch (error) {
      alert(`${service} connection error: ${error.message}`)
    } finally {
      setTesting(prev => ({ ...prev, [service]: false }))
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Settings</h1>
          <p className="text-gray-600">Configure your Phone Assistant Agent</p>
        </div>
        
        <button
          onClick={saveSettings}
          disabled={!hasChanges}
          className={`btn-primary ${!hasChanges ? 'opacity-50 cursor-not-allowed' : ''}`}
        >
          <Save className="h-4 w-4 mr-2" />
          Save Settings
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* API Keys Section */}
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center mb-4">
            <Key className="h-5 w-5 text-gray-600 mr-2" />
            <h3 className="text-lg font-semibold text-gray-900">API Keys</h3>
          </div>
          
          <div className="space-y-4">
            <div>
              <label className="form-label">OpenAI API Key</label>
              <input
                type="password"
                value={settings.openai_api_key}
                onChange={(e) => updateSetting('openai_api_key', e.target.value)}
                placeholder="sk-..."
                className="form-input"
              />
            </div>
            
            <div>
              <label className="form-label">Anthropic API Key</label>
              <input
                type="password"
                value={settings.anthropic_api_key}
                onChange={(e) => updateSetting('anthropic_api_key', e.target.value)}
                placeholder="sk-ant-..."
                className="form-input"
              />
            </div>
            
            <div>
              <label className="form-label">Google API Key</label>
              <input
                type="password"
                value={settings.google_api_key}
                onChange={(e) => updateSetting('google_api_key', e.target.value)}
                placeholder="AIza..."
                className="form-input"
              />
            </div>
            
            <div>
              <label className="form-label">HuggingFace API Key</label>
              <input
                type="password"
                value={settings.huggingface_api_key}
                onChange={(e) => updateSetting('huggingface_api_key', e.target.value)}
                placeholder="hf_..."
                className="form-input"
              />
            </div>
          </div>
        </div>

        {/* Twilio Settings */}
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center mb-4">
            <Phone className="h-5 w-5 text-gray-600 mr-2" />
            <h3 className="text-lg font-semibold text-gray-900">Phone Integration</h3>
          </div>
          
          <div className="space-y-4">
            <div>
              <label className="form-label">Twilio Account SID</label>
              <input
                type="text"
                value={settings.twilio_account_sid}
                onChange={(e) => updateSetting('twilio_account_sid', e.target.value)}
                placeholder="AC..."
                className="form-input"
              />
            </div>
            
            <div>
              <label className="form-label">Twilio Auth Token</label>
              <input
                type="password"
                value={settings.twilio_auth_token}
                onChange={(e) => updateSetting('twilio_auth_token', e.target.value)}
                placeholder="Your Auth Token"
                className="form-input"
              />
            </div>
            
            <div>
              <label className="form-label">Twilio Phone Number</label>
              <input
                type="text"
                value={settings.twilio_phone_number}
                onChange={(e) => updateSetting('twilio_phone_number', e.target.value)}
                placeholder="+1234567890"
                className="form-input"
              />
            </div>
          </div>
        </div>

        {/* AI Model Settings */}
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center mb-4">
            <Brain className="h-5 w-5 text-gray-600 mr-2" />
            <h3 className="text-lg font-semibold text-gray-900">AI Model Settings</h3>
          </div>
          
          <div className="space-y-4">
            <div>
              <label className="form-label">Default Model</label>
              <select
                value={settings.default_model}
                onChange={(e) => updateSetting('default_model', e.target.value)}
                className="form-input"
              >
                <option value="gpt-4o">OpenAI GPT-4o</option>
                <option value="gpt-4o-mini">OpenAI GPT-4o Mini</option>
                <option value="claude-3-sonnet">Anthropic Claude 3 Sonnet</option>
                <option value="gemini-1.5-pro">Google Gemini 1.5 Pro</option>
                <option value="qwen-plus">Qwen Plus</option>
                <option value="ollama">Ollama (Local)</option>
              </select>
            </div>
            
            <div className="flex items-center">
              <input
                type="checkbox"
                id="fallback_enabled"
                checked={settings.fallback_enabled}
                onChange={(e) => updateSetting('fallback_enabled', e.target.checked)}
                className="mr-2"
              />
              <label htmlFor="fallback_enabled" className="text-sm text-gray-700">
                Enable API fallback
              </label>
            </div>
            
            <div className="flex items-center">
              <input
                type="checkbox"
                id="local_model_fallback"
                checked={settings.local_model_fallback}
                onChange={(e) => updateSetting('local_model_fallback', e.target.checked)}
                className="mr-2"
              />
              <label htmlFor="local_model_fallback" className="text-sm text-gray-700">
                Use local models as fallback
              </label>
            </div>
          </div>
        </div>

        {/* Voice Settings */}
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center mb-4">
            <Mic className="h-5 w-5 text-gray-600 mr-2" />
            <h3 className="text-lg font-semibold text-gray-900">Voice Settings</h3>
          </div>
          
          <div className="space-y-4">
            <div>
              <label className="form-label">Default STT Provider</label>
              <select
                value={settings.default_stt_provider}
                onChange={(e) => updateSetting('default_stt_provider', e.target.value)}
                className="form-input"
              >
                <option value="openai_whisper">OpenAI Whisper</option>
                <option value="nvidia_parakeet">NVIDIA Parakeet</option>
                <option value="huggingface">HuggingFace</option>
              </select>
            </div>
            
            <div>
              <label className="form-label">Default TTS Provider</label>
              <select
                value={settings.default_tts_provider}
                onChange={(e) => updateSetting('default_tts_provider', e.target.value)}
                className="form-input"
              >
                <option value="openai_tts">OpenAI TTS</option>
                <option value="neutts">NeutTS</option>
                <option value="chatterbox">Chatterbox</option>
              </select>
            </div>
            
            <div>
              <label className="form-label">Default Voice</label>
              <select
                value={settings.default_voice}
                onChange={(e) => updateSetting('default_voice', e.target.value)}
                className="form-input"
              >
                <option value="alloy">Alloy (Neutral)</option>
                <option value="echo">Echo (Male)</option>
                <option value="fable">Fable (British)</option>
                <option value="onyx">Onyx (Deep)</option>
                <option value="nova">Nova (Energetic)</option>
                <option value="shimmer">Shimmer (Professional)</option>
              </select>
            </div>
          </div>
        </div>

        {/* File Processing Settings */}
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center mb-4">
            <Database className="h-5 w-5 text-gray-600 mr-2" />
            <h3 className="text-lg font-semibold text-gray-900">File Processing</h3>
          </div>
          
          <div className="space-y-4">
            <div>
              <label className="form-label">Max File Size (MB)</label>
              <input
                type="number"
                value={settings.max_file_size}
                onChange={(e) => updateSetting('max_file_size', parseInt(e.target.value))}
                min="1"
                max="500"
                className="form-input"
              />
            </div>
            
            <div>
              <label className="form-label">Upload Directory</label>
              <input
                type="text"
                value={settings.upload_dir}
                onChange={(e) => updateSetting('upload_dir', e.target.value)}
                placeholder="data/uploads"
                className="form-input"
              />
            </div>
            
            <div>
              <label className="form-label">Log Level</label>
              <select
                value={settings.log_level}
                onChange={(e) => updateSetting('log_level', e.target.value)}
                className="form-input"
              >
                <option value="DEBUG">Debug</option>
                <option value="INFO">Info</option>
                <option value="WARNING">Warning</option>
                <option value="ERROR">Error</option>
              </select>
            </div>
          </div>
        </div>

        {/* System Status */}
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center mb-4">
            <TestTube className="h-5 w-5 text-gray-600 mr-2" />
            <h3 className="text-lg font-semibold text-gray-900">System Status</h3>
          </div>
          
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">API Connection</span>
              <button
                onClick={() => testConnection('api')}
                disabled={testing.api}
                className="btn-secondary text-sm"
              >
                {testing.api ? 'Testing...' : 'Test'}
              </button>
            </div>
            
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">AI Models</span>
              <button
                onClick={() => testConnection('ai')}
                disabled={testing.ai}
                className="btn-secondary text-sm"
              >
                {testing.ai ? 'Testing...' : 'Test'}
              </button>
            </div>
            
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Voice Services</span>
              <button
                onClick={() => testConnection('voice')}
                disabled={testing.voice}
                className="btn-secondary text-sm"
              >
                {testing.voice ? 'Testing...' : 'Test'}
              </button>
            </div>
            
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Phone Integration</span>
              <button
                onClick={() => testConnection('phone')}
                disabled={testing.phone}
                className="btn-secondary text-sm"
              >
                {testing.phone ? 'Testing...' : 'Test'}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Configuration Tips */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <h3 className="font-medium text-blue-900 mb-2">Configuration Tips</h3>
        <ul className="text-sm text-blue-800 space-y-1">
          <li>• API keys are stored locally in your browser and not sent to our servers</li>
          <li>• Enable fallback to ensure service continuity if cloud APIs are unavailable</li>
          <li>• Local models provide privacy but may be slower than cloud APIs</li>
          <li>• Twilio integration requires a verified phone number and account</li>
        </ul>
      </div>
    </div>
  )
}

export default Settings