import { useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import {
  useKnowledgeBases,
  useCreateKnowledgeBase,
  useDocuments,
  useUploadDocument,
  useIngestDocument,
} from '@/hooks/useKnowledge'
import { FileUploadZone } from '@/components/knowledge/FileUploadZone'
import { DocumentList } from '@/components/knowledge/DocumentList'

export function KnowledgeManagerPage() {
  const { agentId } = useParams()
  const { data: kbData, isLoading: kbLoading } = useKnowledgeBases(agentId)
  const createKb = useCreateKnowledgeBase(agentId || '')
  const [uploadMessage, setUploadMessage] = useState<string | null>(null)

  // Auto-create a default knowledge base if none exists for this agent
  useEffect(() => {
    if (!kbLoading && kbData && kbData.items.length === 0 && agentId && !createKb.isPending) {
      createKb.mutate('Default')
    }
  }, [kbLoading, kbData, agentId, createKb])

  const kbId = kbData?.items[0]?.id
  const { data: docData } = useDocuments(kbId)
  const upload = useUploadDocument(kbId || '')
  const ingest = useIngestDocument(kbId || '')

  if (kbLoading || (!kbId && createKb.isPending)) {
    return (
      <div className="p-6 max-w-3xl">
        <h1 className="text-2xl font-bold mb-6">Knowledge Base</h1>
        <p className="text-sm text-[hsl(var(--muted-foreground))]">Loading...</p>
      </div>
    )
  }

  if (!kbId) {
    return (
      <div className="p-6 max-w-3xl">
        <h1 className="text-2xl font-bold mb-6">Knowledge Base</h1>
        <p className="text-sm text-red-400">Failed to initialise knowledge base.</p>
      </div>
    )
  }

  return (
    <div className="p-6 max-w-3xl">
      <h1 className="text-2xl font-bold mb-6">Knowledge Base</h1>
      <div className="mb-6">
        <FileUploadZone
          isUploading={upload.isPending}
          onUpload={(file) => {
            setUploadMessage(null)
            upload.mutate({ file, autoIngest: true }, {
              onSuccess: () => setUploadMessage('File uploaded successfully'),
              onError: (err) => setUploadMessage(`Upload failed: ${err.message}`),
            })
          }}
        />
        {uploadMessage && (
          <p className={`text-sm mt-2 ${uploadMessage.startsWith('Upload failed') ? 'text-red-400' : 'text-green-400'}`}>
            {uploadMessage}
          </p>
        )}
      </div>
      <h2 className="text-lg font-semibold mb-3">Documents</h2>
      <DocumentList
        documents={docData?.items || []}
        onIngest={(docId) => ingest.mutate(docId)}
      />
    </div>
  )
}
