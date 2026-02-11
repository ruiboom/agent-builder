import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { useDocuments, useUploadDocument, useIngestDocument } from '@/hooks/useKnowledge'
import { FileUploadZone } from '@/components/knowledge/FileUploadZone'
import { DocumentList } from '@/components/knowledge/DocumentList'

export function KnowledgeManagerPage() {
  const { agentId } = useParams()
  // For now, use agentId as kbId — in real usage, select from KB list
  const kbId = agentId || ''
  const { data } = useDocuments(kbId)
  const upload = useUploadDocument(kbId)
  const ingest = useIngestDocument(kbId)
  const [_uploadMessage, setUploadMessage] = useState<string | null>(null)

  return (
    <div className="p-6 max-w-3xl">
      <h1 className="text-2xl font-bold mb-6">Knowledge Base</h1>
      <div className="mb-6">
        <FileUploadZone
          isUploading={upload.isPending}
          onUpload={(file) => {
            upload.mutate({ file, autoIngest: true }, {
              onSuccess: () => setUploadMessage('File uploaded successfully'),
              onError: (err) => setUploadMessage(`Upload failed: ${err.message}`),
            })
          }}
        />
      </div>
      <h2 className="text-lg font-semibold mb-3">Documents</h2>
      <DocumentList
        documents={data?.items || []}
        onIngest={(docId) => ingest.mutate(docId)}
      />
    </div>
  )
}
