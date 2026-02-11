import { useState, useCallback, useRef } from 'react'
import { Upload } from 'lucide-react'
import { cn } from '@/lib/utils'

const ACCEPTED_EXTENSIONS = ['.txt', '.csv', '.json', '.docx', '.pdf']
const MAX_SIZE = 10 * 1024 * 1024

interface FileUploadZoneProps {
  onUpload: (file: File) => void
  isUploading?: boolean
}

export function FileUploadZone({ onUpload, isUploading }: FileUploadZoneProps) {
  const [dragOver, setDragOver] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const inputRef = useRef<HTMLInputElement>(null)

  const validateAndUpload = useCallback((file: File) => {
    setError(null)
    const ext = '.' + file.name.split('.').pop()?.toLowerCase()
    if (!ACCEPTED_EXTENSIONS.includes(ext)) {
      setError(`Unsupported file type: ${ext}. Accepted: ${ACCEPTED_EXTENSIONS.join(', ')}`)
      return
    }
    if (file.size > MAX_SIZE) {
      setError('File too large. Maximum size is 10 MB.')
      return
    }
    if (file.size === 0) {
      setError('File is empty.')
      return
    }
    onUpload(file)
  }, [onUpload])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
    const file = e.dataTransfer.files[0]
    if (file) validateAndUpload(file)
  }, [validateAndUpload])

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) validateAndUpload(file)
  }

  return (
    <div>
      <div
        onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        onClick={() => inputRef.current?.click()}
        className={cn(
          'border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colours',
          dragOver ? 'border-[hsl(var(--primary))] bg-[hsl(var(--primary))]/5' : 'border-[hsl(var(--border))]',
          isUploading && 'opacity-50 pointer-events-none'
        )}
      >
        <Upload className="h-8 w-8 mx-auto mb-2 text-[hsl(var(--muted-foreground))]" />
        <p className="text-sm text-[hsl(var(--muted-foreground))]">
          {isUploading ? 'Uploading...' : 'Drag and drop a file here, or click to browse'}
        </p>
        <p className="text-xs text-[hsl(var(--muted-foreground))] mt-1">
          Accepted: {ACCEPTED_EXTENSIONS.join(', ')} (max 10 MB)
        </p>
        <input ref={inputRef} type="file" accept={ACCEPTED_EXTENSIONS.join(',')} onChange={handleFileSelect} className="hidden" />
      </div>
      {error && <p className="text-sm text-red-400 mt-2">{error}</p>}
    </div>
  )
}
