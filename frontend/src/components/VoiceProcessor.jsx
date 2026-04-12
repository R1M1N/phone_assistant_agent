import React, { useState, useRef } from 'react'
import { 
  Mic, 
  MicOff, 
  Play, 
  Pause, 
  Download, 
  Upload,
  Volume2,
  Settings,
  Loader
} from 'lucide-react'

const VoiceProcessor = () => {
  const [isRecording, setIsRecording] = useState(false)
  const [audioBlob, setAudioBlob] = useState(null)
  const [transcription, setTranscription] = useState('')
  const [isTranscribing, setIsTranscribing] = useState(false)
  const [ttsText, setTtsText] = useState('')
  const [generatedAudio, setGeneratedAudio] = useState(null)
  const [isGeneratingTTS, setIsGeneratingTTS] = useState(false)
  const [selectedVoice, setSelectedVoice] = useState('alloy')
  const [speechProvider, setSpeechProvider] = useState('openai_whisper')
  const [ttsProvider, setTtsProvider] = useState('openai_tts')
  
  const mediaRecorderRef = useRef(null)
  const audioChunksRef = useRef([])

  const availableVoices = {
    openai: ['alloy', 'echo', 'fable', 'onyx', 'nova', 'shimmer'],
    neutts: ['default', 'professional', 'casual'],
    chatterbox: ['voice_1', 'voice_2', 'voice_3']
  }

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      mediaRecorderRef.current = new MediaRecorder(stream)
      audioChunksRef.current = []

      mediaRecorderRef.current.ondataavailable = (event) => {
        audioChunksRef.current.push(event.data)
      }

      mediaRecorderRef.current.onstop = () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' })
        setAudioBlob(audioBlob)
        
        // Stop all tracks
        stream.getTracks().forEach(track => track.stop())
      }

      mediaRecorderRef.current.start()
      setIsRecording(true)
    } catch (error) {
      console.error('Error starting recording:', error)
      alert('Could not access microphone. Please check permissions.')
    }
  }

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop()
      setIsRecording(false)
    }
  }

  const transcribeAudio = async () => {
    if (!audioBlob) {
      alert('Please record audio first.')
      return
    }

    setIsTranscribing(true)
    try {
      const formData = new FormData()
      formData.append('audio', audioBlob, 'recording.wav')
      formData.append('language', 'en')
      formData.append('provider', speechProvider)

      const response = await fetch('http://localhost:8000/api/v1/voice/speech-to-text', {
        method: 'POST',
        body: formData
      })

      if (response.ok) {
        const result = await response.json()
        setTranscription(result.transcription || 'No transcription available')
      } else {
        throw new Error('Transcription failed')
      }
    } catch (error) {
      console.error('Transcription error:', error)
      setTranscription('Error: Could not transcribe audio')
    } finally {
      setIsTranscribing(false)
    }
  }

  const generateTTS = async () => {
    if (!ttsText.trim()) {
      alert('Please enter text to convert to speech.')
      return
    }

    setIsGeneratingTTS(true)
    try {
      const formData = new FormData()
      formData.append('text', ttsText)
      formData.append('voice_id', selectedVoice)
      formData.append('provider', ttsProvider)

      const response = await fetch('http://localhost:8000/api/v1/voice/text-to-speech', {
        method: 'POST',
        body: formData
      })

      if (response.ok) {
        const audioBlob = await response.blob()
        setGeneratedAudio(audioBlob)
      } else {
        throw new Error('TTS generation failed')
      }
    } catch (error) {
      console.error('TTS error:', error)
      alert('Could not generate speech. Please try again.')
    } finally {
      setIsGeneratingTTS(false)
    }
  }

  const downloadAudio = (audioBlob, filename) => {
    const url = URL.createObjectURL(audioBlob)
    const a = document.createElement('a')
    a.href = url
    a.download = filename
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  }

  const playAudio = (audioBlob) => {
    const url = URL.createObjectURL(audioBlob)
    const audio = new Audio(url)
    audio.play()
  }

  const clearAll = () => {
    setAudioBlob(null)
    setTranscription('')
    setTtsText('')
    setGeneratedAudio(null)
    setIsRecording(false)
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Voice Processing Tools</h1>
        <p className="text-gray-600">Convert speech to text and text to speech using AI models</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Speech-to-Text Section */}
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Speech to Text</h3>
            <select
              value={speechProvider}
              onChange={(e) => setSpeechProvider(e.target.value)}
              className="form-input text-sm"
            >
              <option value="openai_whisper">OpenAI Whisper</option>
              <option value="nvidia_parakeet">NVIDIA Parakeet</option>
              <option value="huggingface">HuggingFace</option>
            </select>
          </div>

          {/* Recording Controls */}
          <div className="text-center mb-6">
            <div className="mb-4">
              <div className={`w-24 h-24 mx-auto rounded-full flex items-center justify-center ${
                isRecording ? 'bg-red-500 animate-pulse' : 'bg-gray-200'
              }`}>
                {isRecording ? (
                  <MicOff className="h-10 w-10 text-white" />
                ) : (
                  <Mic className="h-10 w-10 text-gray-600" />
                )}
              </div>
            </div>
            
            <div className="space-x-4">
              {!isRecording ? (
                <button
                  onClick={startRecording}
                  className="btn-primary"
                >
                  <Mic className="h-4 w-4 mr-2" />
                  Start Recording
                </button>
              ) : (
                <button
                  onClick={stopRecording}
                  className="btn-danger"
                >
                  <MicOff className="h-4 w-4 mr-2" />
                  Stop Recording
                </button>
              )}
              
              <button
                onClick={transcribeAudio}
                disabled={!audioBlob || isTranscribing}
                className="btn-secondary"
              >
                {isTranscribing ? (
                  <>
                    <Loader className="h-4 w-4 mr-2 animate-spin" />
                    Transcribing...
                  </>
                ) : (
                  <>
                    <Volume2 className="h-4 w-4 mr-2" />
                    Transcribe
                  </>
                )}
              </button>
            </div>
          </div>

          {/* Audio Playback */}
          {audioBlob && (
            <div className="mb-4 p-4 bg-gray-50 rounded-lg">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Recorded Audio</span>
                <div className="space-x-2">
                  <button
                    onClick={() => playAudio(audioBlob)}
                    className="btn-secondary text-sm"
                  >
                    <Play className="h-4 w-4 mr-1" />
                    Play
                  </button>
                  <button
                    onClick={() => downloadAudio(audioBlob, 'recording.wav')}
                    className="btn-secondary text-sm"
                  >
                    <Download className="h-4 w-4 mr-1" />
                    Download
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* Transcription Result */}
          {transcription && (
            <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
              <h4 className="font-medium text-green-900 mb-2">Transcription</h4>
              <p className="text-green-800 whitespace-pre-wrap">{transcription}</p>
            </div>
          )}
        </div>

        {/* Text-to-Speech Section */}
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Text to Speech</h3>
            <select
              value={ttsProvider}
              onChange={(e) => setTtsProvider(e.target.value)}
              className="form-input text-sm"
            >
              <option value="openai_tts">OpenAI TTS</option>
              <option value="neutts">NeutTS</option>
              <option value="chatterbox">Chatterbox</option>
            </select>
          </div>

          {/* Text Input */}
          <div className="mb-4">
            <label className="form-label">Text to Convert</label>
            <textarea
              value={ttsText}
              onChange={(e) => setTtsText(e.target.value)}
              placeholder="Enter the text you want to convert to speech..."
              className="form-input"
              rows="4"
            />
          </div>

          {/* Voice Selection */}
          <div className="mb-4">
            <label className="form-label">Voice Selection</label>
            <select
              value={selectedVoice}
              onChange={(e) => setSelectedVoice(e.target.value)}
              className="form-input"
            >
              {availableVoices[ttsProvider]?.map((voice) => (
                <option key={voice} value={voice}>
                  {voice.charAt(0).toUpperCase() + voice.slice(1)}
                </option>
              ))}
            </select>
          </div>

          {/* Generate Button */}
          <div className="text-center mb-4">
            <button
              onClick={generateTTS}
              disabled={!ttsText.trim() || isGeneratingTTS}
              className="btn-primary"
            >
              {isGeneratingTTS ? (
                <>
                  <Loader className="h-4 w-4 mr-2 animate-spin" />
                  Generating...
                </>
              ) : (
                <>
                  <Volume2 className="h-4 w-4 mr-2" />
                  Generate Speech
                </>
              )}
            </button>
          </div>

          {/* Generated Audio Playback */}
          {generatedAudio && (
            <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
              <div className="flex items-center justify-between mb-2">
                <h4 className="font-medium text-blue-900">Generated Audio</h4>
                <div className="space-x-2">
                  <button
                    onClick={() => playAudio(generatedAudio)}
                    className="btn-secondary text-sm"
                  >
                    <Play className="h-4 w-4 mr-1" />
                    Play
                  </button>
                  <button
                    onClick={() => downloadAudio(generatedAudio, 'generated_speech.wav')}
                    className="btn-secondary text-sm"
                  >
                    <Download className="h-4 w-4 mr-1" />
                    Download
                  </button>
                </div>
              </div>
              <div className="audio-visualizer">
                {[...Array(5)].map((_, i) => (
                  <div key={i} className="audio-bar"></div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Voice Samples */}
      <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Voice Samples</h3>
        <p className="text-gray-600 mb-4">Preview different voices available for text-to-speech</p>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {availableVoices.openai.map((voice) => (
            <div key={voice} className="p-4 border border-gray-200 rounded-lg">
              <div className="flex items-center justify-between mb-2">
                <h4 className="font-medium text-gray-900 capitalize">{voice}</h4>
                <button
                  onClick={() => {
                    setSelectedVoice(voice)
                    setTtsText(`This is a sample of the ${voice} voice. How does it sound?`)
                  }}
                  className="btn-secondary text-xs"
                >
                  Use Voice
                </button>
              </div>
              <div className="text-sm text-gray-600">
                {voice === 'alloy' && 'Neutral, balanced voice'}
                {voice === 'echo' && 'Male voice with clear articulation'}
                {voice === 'fable' && 'British accent with character'}
                {voice === 'onyx' && 'Deep, authoritative male voice'}
                {voice === 'nova' && 'Young, energetic female voice'}
                {voice === 'shimmer' && 'Warm, professional female voice'}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Clear All */}
      <div className="text-center">
        <button
          onClick={clearAll}
          className="btn-secondary"
        >
          Clear All
        </button>
      </div>
    </div>
  )
}

export default VoiceProcessor