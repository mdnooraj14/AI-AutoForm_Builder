'use client'

import { createContext, useContext, useState, ReactNode, useCallback } from 'react'
import { Form, UploadedDocument, ExtractedData } from '@/types'

interface FormContextType {
  forms: Form[]
  documents: UploadedDocument[]
  selectedDocument: UploadedDocument | null
  extractedData: ExtractedData | null
  setForms: (forms: Form[]) => void
  setDocuments: (documents: UploadedDocument[]) => void
  setSelectedDocument: (doc: UploadedDocument | null) => void
  setExtractedData: (data: ExtractedData | null) => void
}

const FormContext = createContext<FormContextType | undefined>(undefined)

export function FormProvider({ children }: { children: ReactNode }) {
  const [forms, setForms] = useState<Form[]>([])
  const [documents, setDocuments] = useState<UploadedDocument[]>([])
  const [selectedDocument, setSelectedDocument] = useState<UploadedDocument | null>(null)
  const [extractedData, setExtractedData] = useState<ExtractedData | null>(null)

  const value: FormContextType = {
    forms,
    documents,
    selectedDocument,
    extractedData,
    setForms,
    setDocuments,
    setSelectedDocument,
    setExtractedData,
  }

  return <FormContext.Provider value={value}>{children}</FormContext.Provider>
}

export function useFormContext() {
  const context = useContext(FormContext)
  if (context === undefined) {
    throw new Error('useFormContext must be used within FormProvider')
  }
  return context
}
