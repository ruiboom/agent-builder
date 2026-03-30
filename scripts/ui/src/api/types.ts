export interface Agent {
  id: string
  name: string
  description: string | null
  status: string
  created_at: string
  updated_at: string
}

export interface Graph {
  id: string
  name: string
  description: string | null
  agent_id: string
  created_at: string
  updated_at: string
}

export interface GraphNode {
  id: string
  graph_id: string
  name: string
  node_type: string
  configuration: Record<string, unknown>
  position_x: number | null
  position_y: number | null
  created_at: string
  updated_at: string
}

export interface GraphEdge {
  id: string
  graph_id: string
  source_node_id: string
  target_node_id: string
  edge_type: string
  condition: string | null
  created_at: string
  updated_at: string
}

export interface KnowledgeBase {
  id: string
  name: string
  description: string | null
  agent_id: string
  created_at: string
  updated_at: string
}

export interface Document {
  id: string
  knowledge_base_id: string
  name: string
  source: string
  status: string
  created_at: string
  updated_at: string
}

export interface Prompt {
  id: string
  agent_id: string
  name: string
  content: string
  variables: string[]
  version: number
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface PythonFunction {
  id: string
  agent_id: string
  name: string
  code: string
  description: string | null
  version: number
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface ChatSession {
  session_id: string
  agent_id: string
  created_at: string
}

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}

export interface ChatMessageResponse {
  response: string
}

export interface TestSet {
  id: string
  agent_id: string
  name: string
  description: string | null
  created_at: string
  updated_at: string
}

export interface Turn {
  user: string
  expected: string
  evaluators: string[]
}

export interface TestCase {
  id: string
  test_set_id: string
  name: string
  turns: Turn[]
  created_at: string
  updated_at: string
}

export interface TestRun {
  id: string
  test_set_id: string
  agent_id: string
  status: 'pending' | 'running' | 'completed' | 'failed'
  started_at: string | null
  completed_at: string | null
  created_at: string
  updated_at: string
}

export interface TranscriptEntry {
  role: 'user' | 'assistant'
  content: string
  expected?: string
}

export interface TestResult {
  id: string
  test_run_id: string
  test_case_id: string
  status: 'passed' | 'failed' | 'error'
  scores: Record<string, number>
  transcript: TranscriptEntry[]
  created_at: string
  updated_at: string
}

export interface ValidationError {
  error_type: string
  message: string
  node_ids: string[]
}

export interface ValidationResult {
  is_valid: boolean
  errors: ValidationError[]
}

export interface CaseComparison {
  test_case_id: string
  score_diffs: Record<string, number>
  regressions: string[]
}

export interface ComparisonResult {
  baseline_run_id: string
  current_run_id: string
  cases: CaseComparison[]
  total_regressions: number
}

export interface ListResponse<T> {
  items: T[]
  total: number
}

export interface EvaluatorInfo {
  name: string
  description: string
}

export interface TemplateNodeBlueprint {
  name: string
  node_type: string
  position_x: number
  position_y: number
  configuration: Record<string, unknown>
}

export interface TemplateEdgeBlueprint {
  source_node_name: string
  target_node_name: string
  edge_type: string
  condition: string | null
}

export interface TemplateMetadata {
  id: string
  name: string
  description: string
  category: string
}

export interface TemplateDetail extends TemplateMetadata {
  setup_guidance: string
  nodes: TemplateNodeBlueprint[]
  edges: TemplateEdgeBlueprint[]
}

export interface ApplyTemplateResponse {
  status: string
  node_count: number
  edge_count: number
}
