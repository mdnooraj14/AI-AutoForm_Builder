import axios, { AxiosInstance } from 'axios'
import { User, TokenResponse, Form, UploadedDocument, ExtractedData, FormSubmission } from '@/types'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

class APIClient {
  private client: AxiosInstance
  private token: string | null = null

  constructor() {
    this.client = axios.create({
      baseURL: API_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // Load token from localStorage
    if (typeof window !== 'undefined') {
      this.token = localStorage.getItem('auth_token')
    }

    // Add auth header to requests
    this.client.interceptors.request.use((config) => {
      if (this.token) {
        config.headers.Authorization = `Bearer ${this.token}`
      }
      return config
    })
  }

  // Auth
  async register(email: string, username: string, password: string, fullName?: string) {
    const response = await this.client.post<User>('/auth/register', {
      email,
      username,
      password,
      full_name: fullName,
    })
    return response.data
  }

  async login(email: string, password: string) {
    const response = await this.client.post<TokenResponse>('/auth/login', {
      email,
      password,
    })
    const { access_token, user } = response.data
    this.token = access_token
    localStorage.setItem('auth_token', access_token)
    localStorage.setItem('user', JSON.stringify(user))
    return response.data
  }

  logout() {
    this.token = null
    localStorage.removeItem('auth_token')
    localStorage.removeItem('user')
  }

  // Documents
  async uploadDocument(file: File, userId: number = 1) {
    const formData = new FormData()
    formData.append('file', file)
    const response = await this.client.post<UploadedDocument>(
      '/documents/upload',
      formData,
      {
        headers: { 'Content-Type': 'multipart/form-data' },
        params: { user_id: userId },
      }
    )
    return response.data
  }

  async extractFromDocument(documentId: number) {
    const response = await this.client.post<ExtractedData>(
      `/documents/extract/${documentId}`,
      {}
    )
    return response.data
  }

  async getExtraction(documentId: number) {
    const response = await this.client.get<ExtractedData>(
      `/documents/extraction/${documentId}`
    )
    return response.data
  }

  // Forms
  async createForm(
    title: string,
    description: string,
    schema: Record<string, any>,
    fields: any[],
    userId: number = 1
  ) {
    const response = await this.client.post<Form>('/forms/', {
      title,
      description,
      schema,
      fields,
    })
    return response.data
  }

  async getForm(formId: number) {
    const response = await this.client.get<Form>(`/forms/${formId}`)
    return response.data
  }

  async listForms(skip: number = 0, limit: number = 100) {
    const response = await this.client.get<Form[]>('/forms/', {
      params: { skip, limit },
    })
    return response.data
  }

  async updateForm(formId: number, data: Partial<Form>) {
    const response = await this.client.put<Form>(`/forms/${formId}`, data)
    return response.data
  }

  // Submissions
  async createSubmission(formId: number, formData: Record<string, any>, userId: number = 1) {
    const response = await this.client.post<FormSubmission>('/submissions/', {
      form_id: formId,
      form_data: formData,
    })
    return response.data
  }

  async getSubmission(submissionId: number) {
    const response = await this.client.get<FormSubmission>(
      `/submissions/${submissionId}`
    )
    return response.data
  }

  async getFormSubmissions(formId: number, skip: number = 0, limit: number = 100) {
    const response = await this.client.get<FormSubmission[]>(
      `/submissions/form/${formId}`,
      {
        params: { skip, limit },
      }
    )
    return response.data
  }

  // Extraction with Ollama
  async extractWithOllama(text: string, prompt?: string) {
    const response = await this.client.post('/submissions/extract', {
      text,
      prompt,
    })
    return response.data
  }

  // Auto-fill
  async autoFillForm(documentId: number, formId: number) {
    const response = await this.client.post(
      `/submissions/auto-fill/${documentId}/${formId}`,
      {}
    )
    return response.data
  }
}

export const apiClient = new APIClient()
