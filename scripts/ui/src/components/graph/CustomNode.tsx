import { memo } from 'react'
import { Handle, Position } from '@xyflow/react'
import type { NodeProps, Node } from '@xyflow/react'
import { cn } from '@/lib/utils'

const borderColours: Record<string, string> = {
  entry: 'border-green-500',
  exit: 'border-red-500',
  entry_exit: 'border-blue-500',
  processing: 'border-gray-500',
}

type CustomNodeData = {
  label: string
  nodeType: string
  errors?: number
}

type CustomFlowNode = Node<CustomNodeData, 'custom'>

function CustomNodeComponent({ data, selected }: NodeProps<CustomFlowNode>) {
  const borderColour = borderColours[data.nodeType] || 'border-gray-500'

  return (
    <div className={cn(
      'px-4 py-2 rounded-lg border-2 bg-[hsl(var(--card))] min-w-[120px] relative',
      borderColour,
      selected && 'ring-2 ring-[hsl(var(--ring))]'
    )}>
      <Handle type="target" position={Position.Top} className="!bg-[hsl(var(--foreground))]" />
      <div className="text-sm font-medium">{data.label}</div>
      <div className="text-xs text-[hsl(var(--muted-foreground))]">{data.nodeType}</div>
      {data.errors && data.errors > 0 && (
        <div className="absolute -top-2 -right-2 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
          {data.errors}
        </div>
      )}
      <Handle type="source" position={Position.Bottom} className="!bg-[hsl(var(--foreground))]" />
    </div>
  )
}

export const CustomNode = memo(CustomNodeComponent)
