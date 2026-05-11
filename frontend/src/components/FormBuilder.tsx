'use client'

import { useState } from 'react'
import { FormFieldDefinition } from '@/types'
import { Trash2 } from 'lucide-react'

interface FormBuilderProps {
  onSave: (title: string, description: string, fields: FormFieldDefinition[]) => void
  isLoading?: boolean
}

export function FormBuilder({ onSave, isLoading = false }: FormBuilderProps) {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [fields, setFields] = useState<FormFieldDefinition[]>([])
  const [nextOrder, setNextOrder] = useState(1)

  const fieldTypes = [
    'text',
    'textarea',
    'email',
    'phone',
    'number',
    'date',
    'dropdown',
    'radio',
    'checkbox',
    'file',
    'signature',
  ]

  function addField() {
    const newField: FormFieldDefinition = {
      field_name: `field_${nextOrder}`,
      field_type: 'text',
      label: `Field ${nextOrder}`,
      required: false,
      order: nextOrder,
      visible: true,
    }
    setFields([...fields, newField])
    setNextOrder(nextOrder + 1)
  }

  function updateField(index: number, updates: Partial<FormFieldDefinition>) {
    const updatedFields = [...fields]
    updatedFields[index] = { ...updatedFields[index], ...updates }
    setFields(updatedFields)
  }

  function removeField(index: number) {
    setFields(fields.filter((_, i) => i !== index))
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    onSave(title, description, fields)
  }

  return (
    <div className="max-w-4xl mx-auto p-6">
      <form onSubmit={handleSubmit} className="space-y-6">
        <div>
          <label className="block text-sm font-medium mb-2">Form Title</label>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
            className="w-full px-3 py-2 border rounded-md"
            placeholder="Enter form title"
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">Description</label>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            className="w-full px-3 py-2 border rounded-md"
            placeholder="Enter form description"
            rows={3}
          />
        </div>

        <div>
          <h3 className="text-lg font-semibold mb-4">Form Fields</h3>

          {fields.length === 0 ? (
            <p className="text-gray-500">No fields added yet</p>
          ) : (
            <div className="space-y-4">
              {fields.map((field, index) => (
                <div key={index} className="p-4 border rounded-lg">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium mb-1">Field Name</label>
                      <input
                        type="text"
                        value={field.field_name}
                        onChange={(e) =>
                          updateField(index, { field_name: e.target.value })
                        }
                        className="w-full px-3 py-2 border rounded-md text-sm"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium mb-1">Type</label>
                      <select
                        value={field.field_type}
                        onChange={(e) =>
                          updateField(index, { field_type: e.target.value as any })
                        }
                        className="w-full px-3 py-2 border rounded-md text-sm"
                      >
                        {fieldTypes.map((type) => (
                          <option key={type} value={type}>
                            {type}
                          </option>
                        ))}
                      </select>
                    </div>

                    <div className="col-span-2">
                      <label className="block text-sm font-medium mb-1">Label</label>
                      <input
                        type="text"
                        value={field.label}
                        onChange={(e) => updateField(index, { label: e.target.value })}
                        className="w-full px-3 py-2 border rounded-md text-sm"
                      />
                    </div>

                    <div className="col-span-2">
                      <label className="block text-sm font-medium mb-1">Mapping Key</label>
                      <input
                        type="text"
                        value={field.mapping_key || ''}
                        onChange={(e) =>
                          updateField(index, { mapping_key: e.target.value })
                        }
                        className="w-full px-3 py-2 border rounded-md text-sm"
                        placeholder="Key to match extracted data"
                      />
                    </div>

                    <div>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={field.required}
                          onChange={(e) =>
                            updateField(index, { required: e.target.checked })
                          }
                          className="rounded"
                        />
                        <span className="text-sm">Required</span>
                      </label>
                    </div>

                    <div>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={field.visible}
                          onChange={(e) =>
                            updateField(index, { visible: e.target.checked })
                          }
                          className="rounded"
                        />
                        <span className="text-sm">Visible</span>
                      </label>
                    </div>
                  </div>

                  <button
                    type="button"
                    onClick={() => removeField(index)}
                    className="mt-3 text-red-600 hover:text-red-700 flex items-center gap-1"
                  >
                    <Trash2 className="h-4 w-4" />
                    Remove field
                  </button>
                </div>
              ))}
            </div>
          )}

          <button
            type="button"
            onClick={addField}
            className="mt-4 px-4 py-2 border-2 border-dashed rounded-md text-sm font-medium text-gray-700 hover:bg-gray-50"
          >
            + Add Field
          </button>
        </div>

        <button
          type="submit"
          disabled={isLoading || !title || fields.length === 0}
          className="w-full bg-blue-600 text-white py-2 rounded-md hover:bg-blue-700 disabled:opacity-50"
        >
          {isLoading ? 'Saving...' : 'Save Form'}
        </button>
      </form>
    </div>
  )
}
