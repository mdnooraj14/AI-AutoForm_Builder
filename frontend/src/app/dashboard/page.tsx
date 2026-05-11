'use client'

import { useState } from 'react'
import { useAuth } from '@/context'
import { DocumentUpload, FormBuilder } from '@/components'
import { apiClient } from '@/services'

export default function DashboardPage() {
  const { user, logout } = useAuth()
  const [activeTab, setActiveTab] = useState<'upload' | 'builder' | 'forms'>('upload')
  const [isCreating, setIsCreating] = useState(false)

  if (!user) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <p className="text-xl">Please log in first</p>
        </div>
      </div>
    )
  }

  async function handleCreateForm(
    title: string,
    description: string,
    fields: any[]
  ) {
    setIsCreating(true)
    try {
      const schema = {
        type: 'object',
        properties: fields.reduce(
          (acc, field) => ({
            ...acc,
            [field.field_name]: {
              type: field.field_type,
              title: field.label,
            },
          }),
          {}
        ),
      }
      await apiClient.createForm(title, description, schema, fields)
      alert('Form created successfully!')
      setActiveTab('forms')
    } catch (err: any) {
      alert('Error creating form: ' + err.message)
    } finally {
      setIsCreating(false)
    }
  }

  return (
    <main className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold">Autoform Builder</h1>
          <div className="flex items-center gap-4">
            <span className="text-sm text-gray-600">{user.email}</span>
            <button
              onClick={logout}
              className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <div className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 flex gap-8">
          <button
            onClick={() => setActiveTab('upload')}
            className={`px-4 py-4 font-medium border-b-2 ${
              activeTab === 'upload'
                ? 'border-blue-600 text-blue-600'
                : 'border-transparent text-gray-600 hover:text-gray-900'
            }`}
          >
            Upload Document
          </button>
          <button
            onClick={() => setActiveTab('builder')}
            className={`px-4 py-4 font-medium border-b-2 ${
              activeTab === 'builder'
                ? 'border-blue-600 text-blue-600'
                : 'border-transparent text-gray-600 hover:text-gray-900'
            }`}
          >
            Create Form
          </button>
          <button
            onClick={() => setActiveTab('forms')}
            className={`px-4 py-4 font-medium border-b-2 ${
              activeTab === 'forms'
                ? 'border-blue-600 text-blue-600'
                : 'border-transparent text-gray-600 hover:text-gray-900'
            }`}
          >
            My Forms
          </button>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 py-8">
        {activeTab === 'upload' && (
          <DocumentUpload
            onUploadComplete={(docId) => {
              alert(`Document uploaded with ID: ${docId}`)
            }}
          />
        )}

        {activeTab === 'builder' && (
          <FormBuilder
            onSave={handleCreateForm}
            isLoading={isCreating}
          />
        )}

        {activeTab === 'forms' && (
          <div className="bg-white rounded-lg shadow p-8">
            <p className="text-gray-600">Forms list will be displayed here</p>
          </div>
        )}
      </div>
    </main>
  )
}
