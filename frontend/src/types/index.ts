// Shared types for API integration

export interface User {
  id: number
  email: string
  username: string
  full_name: string | null
  role: 'admin' | 'user'
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface FormFieldDefinition {
  id?: number
  field_name: string
  field_type:
    | 'text'
    | 'textarea'
    | 'email'
    | 'phone'
    | 'number'
    | 'date'
    | 'dropdown'
    | 'radio'
    | 'checkbox'
    | 'file'
    | 'signature'
  label: string
  placeholder?: string
  required: boolean
  validation_rules?: Record<string, any>
  default_value?: string
  mapping_key?: string
  order: number
  visible: boolean
}

export interface Form {
  id: number
  title: string
  description?: string
  version: number
  schema: Record<string, any>
  fields: FormFieldDefinition[]
  created_by_id: number
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface UploadedDocument {
  id: number
  file_name: string
  file_type: string
  file_size: number
  status: 'uploaded' | 'processing' | 'completed' | 'failed'
  created_at: string
}

export interface ExtractedData {
  id: number
  raw_text: string
  structured_data: Record<string, any>
  confidence_score: number
  processing_time: number
  created_at: string
}

export interface FormSubmission {
  id: number
  form_id: number
  document_id?: number
  submitted_by_id: number
  form_data: Record<string, any>
  status: 'draft' | 'submitted' | 'approved' | 'rejected'
  notes?: string
  created_at: string
  updated_at: string
}

export interface ApiResponse<T> {
  data?: T
  message?: string
  error?: string
  status: number
}

export interface TokenResponse {
  access_token: string
  token_type: string
  user: User
}

export interface MappedField {
  value: any
  confidence: number
  mapping_type: 'exact' | 'synonym' | 'semantic'
}
