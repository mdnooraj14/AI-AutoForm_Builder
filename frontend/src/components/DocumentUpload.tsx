'use client'

import { useState } from 'react'
import { Upload } from 'lucide-react'
import { apiClient } from '@/services'

export function DocumentUpload({
  onUploadComplete,
}: {
  onUploadComplete: (docId: number) => void
}) {
  const [isUploading, setIsUploading] = useState(false)
  const [error, setError] = useState('')
  const [fileName, setFileName] = useState('')

  async function handleFileSelect(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0]
    if (!file) return

    setFileName(file.name)
    setIsUploading(true)
    setError('')

    try {
      const doc = await apiClient.uploadDocument(file)
      onUploadComplete(doc.id)
    } catch (err: any) {
      setError(err.message || 'Upload failed')
    } finally {
      setIsUploading(false)
    }
  }

  return (
    <div className="w-full max-w-lg p-6 border-2 border-dashed rounded-lg bg-gray-50">
      <div className="text-center">
        <Upload className="mx-auto h-12 w-12 text-gray-400" />
        <h3 className="mt-2 text-sm font-medium text-gray-900">Upload a document</h3>
        <p className="mt-1 text-sm text-gray-500">
          Drag and drop or click to select. Supports PDF, images, and DOCX files.
        </p>

        {fileName && (
          <p className="mt-2 text-sm text-blue-600">Selected: {fileName}</p>
        )}

        {error && (
          <div className="mt-2 p-3 bg-red-100 text-red-700 rounded text-sm">
            {error}
          </div>
        )}

        <div className="mt-4">
          <label className="cursor-pointer">
            <span className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 inline-block">
              {isUploading ? 'Uploading...' : 'Select file'}
            </span>
            <input
              type="file"
              onChange={handleFileSelect}
              disabled={isUploading}
              className="hidden"
              accept=".pdf,.jpg,.jpeg,.png,.bmp,.docx,.doc"
            />
          </label>
        </div>
      </div>
    </div>
  )
}
