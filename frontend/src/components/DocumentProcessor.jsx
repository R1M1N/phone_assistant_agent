import React, { useState, useCallback } from 'react'
import { 
  Upload, 
  FileText, 
  Download, 
  Eye, 
  CheckCircle, 
  AlertCircle, 
  Loader,
  User,
  Briefcase,
  FileCheck
} from 'lucide-react'

const DocumentProcessor = () => {
  const [documents, setDocuments] = useState([])
  const [isProcessing, setIsProcessing] = useState(false)
  const [selectedDocument, setSelectedDocument] = useState(null)
  const [processingMode, setProcessingMode] = useState('summary')
  const [documentType, setDocumentType] = useState('general')
  const [dragActive, setDragActive] = useState(false)

  const handleDrag = useCallback((e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }, [])

  const handleDrop = useCallback((e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileUpload(e.dataTransfer.files[0])
    }
  }, [])

  const handleFileUpload = async (file) => {
    if (!file) return

    // Validate file type
    const allowedTypes = ['.pdf', '.docx', '.doc', '.txt', '.md']
    const fileExtension = file.name.toLowerCase().slice(file.name.lastIndexOf('.'))
    
    if (!allowedTypes.includes(fileExtension)) {
      alert('Please upload a PDF, Word document, or text file.')
      return
    }

    // Check file size (50MB limit)
    if (file.size > 50 * 1024 * 1024) {
      alert('File size must be less than 50MB.')
      return
    }

    setIsProcessing(true)

    const formData = new FormData()
    formData.append('file', file)
    formData.append('document_type', documentType)
    formData.append('processing_mode', processingMode)

    try {
      const response = await fetch('http://localhost:8000/api/v1/documents/upload', {
        method: 'POST',
        body: formData
      })

      if (response.ok) {
        const result = await response.json()
        const newDocument = {
          id: Date.now(),
          file: file,
          ...result,
          uploadedAt: new Date()
        }
        setDocuments(prev => [newDocument, ...prev])
      } else {
        throw new Error('Upload failed')
      }
    } catch (error) {
      console.error('Upload error:', error)
      alert('Failed to upload and process document. Please try again.')
    } finally {
      setIsProcessing(false)
    }
  }

  const processResumeForInterview = async (file) => {
    setIsProcessing(true)

    const formData = new FormData()
    formData.append('file', file)
    formData.append('job_description', '') // Can be added later

    try {
      const response = await fetch('http://localhost:8000/api/v1/documents/resume-interview', {
        method: 'POST',
        body: formData
      })

      if (response.ok) {
        const result = await response.json()
        const newDocument = {
          id: Date.now(),
          file: file,
          ...result,
          uploadedAt: new Date(),
          processing_result: result.interview_prep
        }
        setDocuments(prev => [newDocument, ...prev])
      } else {
        throw new Error('Interview prep failed')
      }
    } catch (error) {
      console.error('Interview prep error:', error)
      alert('Failed to process resume for interview. Please try again.')
    } finally {
      setIsProcessing(false)
    }
  }

  const DocumentCard = ({ doc }) => (
    <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200 card-hover">
      <div className="flex items-start justify-between">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-blue-100 rounded-lg">
            <FileText className="h-6 w-6 text-blue-600" />
          </div>
          <div>
            <h4 className="font-medium text-gray-900 truncate max-w-xs">
              {doc.file.name}
            </h4>
            <p className="text-sm text-gray-500">
              {(doc.file.size / 1024 / 1024).toFixed(2)} MB • {doc.uploadedAt.toLocaleDateString()}
            </p>
          </div>
        </div>
        
        <div className="flex items-center space-x-2">
          {doc.success ? (
            <CheckCircle className="h-5 w-5 text-green-500" />
          ) : (
            <AlertCircle className="h-5 w-5 text-red-500" />
          )}
          
          <button
            onClick={() => setSelectedDocument(doc)}
            className="btn-secondary text-sm"
          >
            <Eye className="h-4 w-4 mr-1" />
            View
          </button>
        </div>
      </div>
      
      {doc.success && doc.processing_result && (
        <div className="mt-4 p-4 bg-gray-50 rounded-lg">
          <h5 className="font-medium text-gray-900 mb-2">Summary</h5>
          <p className="text-sm text-gray-700 line-clamp-3">
            {doc.processing_result.summary}
          </p>
        </div>
      )}
    </div>
  )

  const DocumentDetail = ({ doc }) => {
    if (!doc) return null

    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full max-h-screen overflow-hidden">
          <div className="p-6 border-b border-gray-200">
            <div className="flex justify-between items-center">
              <h3 className="text-xl font-semibold text-gray-900">
                {doc.file.name}
              </h3>
              <button
                onClick={() => setSelectedDocument(null)}
                className="text-gray-400 hover:text-gray-600"
              >
                ×
              </button>
            </div>
          </div>
          
          <div className="p-6 overflow-y-auto max-h-96">
            {doc.processing_result && (
              <div className="space-y-6">
                <div>
                  <h4 className="font-medium text-gray-900 mb-2">Summary</h4>
                  <p className="text-gray-700">{doc.processing_result.summary}</p>
                </div>
                
                {doc.processing_result.key_points && doc.processing_result.key_points.length > 0 && (
                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Key Points</h4>
                    <ul className="list-disc list-inside space-y-1">
                      {doc.processing_result.key_points.map((point, index) => (
                        <li key={index} className="text-gray-700">{point}</li>
                      ))}
                    </ul>
                  </div>
                )}
                
                {doc.processing_result.suggestions && doc.processing_result.suggestions.length > 0 && (
                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Suggestions</h4>
                    <ul className="list-disc list-inside space-y-1">
                      {doc.processing_result.suggestions.map((suggestion, index) => (
                        <li key={index} className="text-gray-700">{suggestion}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Document Processor</h1>
        <p className="text-gray-600">Upload and analyze documents with AI</p>
      </div>

      {/* Upload Section */}
      <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Upload Document</h3>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
          <div>
            <label className="form-label">Document Type</label>
            <select
              value={documentType}
              onChange={(e) => setDocumentType(e.target.value)}
              className="form-input"
            >
              <option value="general">General</option>
              <option value="resume">Resume</option>
              <option value="contract">Contract</option>
              <option value="letter">Letter</option>
              <option value="report">Report</option>
              <option value="invoice">Invoice</option>
            </select>
          </div>
          
          <div>
            <label className="form-label">Processing Mode</label>
            <select
              value={processingMode}
              onChange={(e) => setProcessingMode(e.target.value)}
              className="form-input"
            >
              <option value="summary">Summary</option>
              <option value="analysis">Analysis</option>
              <option value="extraction">Extraction</option>
              <option value="review">Review</option>
              <option value="interview_prep">Interview Prep</option>
            </select>
          </div>
          
          <div className="flex items-end">
            <button
              onClick={() => document.getElementById('file-input').click()}
              className="btn-primary w-full"
            >
              <Upload className="h-4 w-4 mr-2" />
              Choose File
            </button>
            <input
              id="file-input"
              type="file"
              className="hidden"
              accept=".pdf,.docx,.doc,.txt,.md"
              onChange={(e) => e.target.files[0] && handleFileUpload(e.target.files[0])}
            />
          </div>
        </div>

        {/* Drag and Drop Area */}
        <div
          className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
            dragActive
              ? 'border-blue-500 bg-blue-50'
              : 'border-gray-300 hover:border-gray-400'
          }`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
        >
          <Upload className="h-12 w-12 mx-auto text-gray-400 mb-4" />
          <p className="text-lg font-medium text-gray-900 mb-2">
            Drop your file here or click to browse
          </p>
          <p className="text-sm text-gray-500">
            Supports PDF, Word, Text, and Markdown files up to 50MB
          </p>
        </div>

        {/* Quick Actions */}
        <div className="mt-4 flex flex-wrap gap-2">
          <button
            onClick={() => setProcessingMode('interview_prep')}
            className={`btn-secondary text-sm ${
              processingMode === 'interview_prep' ? 'bg-blue-50 border-blue-500' : ''
            }`}
          >
            <User className="h-4 w-4 mr-1" />
            Resume Interview Prep
          </button>
          
          <button
            onClick={() => setProcessingMode('review')}
            className={`btn-secondary text-sm ${
              processingMode === 'review' ? 'bg-blue-50 border-blue-500' : ''
            }`}
          >
            <FileCheck className="h-4 w-4 mr-1" />
            Document Review
          </button>
          
          <button
            onClick={() => setProcessingMode('extraction')}
            className={`btn-secondary text-sm ${
              processingMode === 'extraction' ? 'bg-blue-50 border-blue-500' : ''
            }`}
          >
            <Briefcase className="h-4 w-4 mr-1" />
            Data Extraction
          </button>
        </div>
      </div>

      {/* Processing Status */}
      {isProcessing && (
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center space-x-3">
            <Loader className="h-6 w-6 animate-spin text-blue-500" />
            <div>
              <h4 className="font-medium text-gray-900">Processing Document</h4>
              <p className="text-sm text-gray-600">
                Analyzing document with AI models...
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Documents List */}
      <div>
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-lg font-semibold text-gray-900">Processed Documents</h3>
          <span className="text-sm text-gray-500">
            {documents.length} document{documents.length !== 1 ? 's' : ''}
          </span>
        </div>
        
        {documents.length === 0 ? (
          <div className="bg-white p-8 rounded-lg shadow-sm border border-gray-200 text-center">
            <FileText className="h-16 w-16 mx-auto text-gray-300 mb-4" />
            <h4 className="text-lg font-medium text-gray-900 mb-2">No documents yet</h4>
            <p className="text-gray-600">
              Upload your first document to get started
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            {documents.map((doc) => (
              <DocumentCard key={doc.id} doc={doc} />
            ))}
          </div>
        )}
      </div>

      {/* Document Detail Modal */}
      <DocumentDetail doc={selectedDocument} />
    </div>
  )
}

export default DocumentProcessor