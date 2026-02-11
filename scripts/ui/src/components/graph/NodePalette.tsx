import { ArrowDownToLine, ArrowUpFromLine, ArrowRightLeft, Cog } from 'lucide-react'

const nodeTypes = [
  { type: 'entry', label: 'Entry', icon: ArrowDownToLine, colour: 'text-green-400 border-green-500/30' },
  { type: 'exit', label: 'Exit', icon: ArrowUpFromLine, colour: 'text-red-400 border-red-500/30' },
  { type: 'entry_exit', label: 'Entry/Exit', icon: ArrowRightLeft, colour: 'text-blue-400 border-blue-500/30' },
  { type: 'processing', label: 'Processing', icon: Cog, colour: 'text-gray-400 border-gray-500/30' },
]

export function NodePalette() {
  const onDragStart = (e: React.DragEvent, nodeType: string) => {
    e.dataTransfer.setData('application/node-type', nodeType)
    e.dataTransfer.effectAllowed = 'move'
  }

  return (
    <div className="w-48 border-r border-[hsl(var(--border))] p-3 space-y-2">
      <p className="text-xs font-medium text-[hsl(var(--muted-foreground))] uppercase tracking-wider mb-3">
        Node Palette
      </p>
      {nodeTypes.map((nt) => (
        <div
          key={nt.type}
          draggable
          onDragStart={(e) => onDragStart(e, nt.type)}
          className={`flex items-center gap-2 px-3 py-2 rounded-md border ${nt.colour} bg-[hsl(var(--card))] cursor-grab active:cursor-grabbing hover:opacity-80 transition-opacity text-sm`}
        >
          <nt.icon className="h-4 w-4" />
          {nt.label}
        </div>
      ))}
    </div>
  )
}
