const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";
const REQUEST_TIMEOUT = 30000;

interface RequestOptions {
  method?: string;
  body?: unknown;
  headers?: Record<string, string>;
  params?: Record<string, string | undefined>;
  signal?: AbortSignal;
}

class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
    this.name = "ApiError";
  }
}

async function request<T>(endpoint: string, options: RequestOptions = {}): Promise<T> {
  const { method = "GET", body, headers = {}, params } = options;

  let url = `${API_BASE_URL}${endpoint}`;

  if (params) {
    const searchParams = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined) searchParams.append(key, value);
    });
    const qs = searchParams.toString();
    if (qs) url += `?${qs}`;
  }

  const token = typeof window !== "undefined" ? localStorage.getItem("access_token") : null;

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), REQUEST_TIMEOUT);

  try {
    const response = await fetch(url, {
      method,
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...headers,
      },
      body: body ? JSON.stringify(body) : undefined,
      signal: options.signal || controller.signal,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: "Request failed" }));
      throw new ApiError(error.detail || "Request failed", response.status);
    }

    if (response.status === 204) return undefined as T;
    return response.json();
  } finally {
    clearTimeout(timeoutId);
  }
}

export const api = {
  get: <T>(endpoint: string, params?: Record<string, string | undefined>) =>
    request<T>(endpoint, { params }),

  post: <T>(endpoint: string, body?: unknown) =>
    request<T>(endpoint, { method: "POST", body }),

  patch: <T>(endpoint: string, body?: unknown) =>
    request<T>(endpoint, { method: "PATCH", body }),

  delete: <T>(endpoint: string) =>
    request<T>(endpoint, { method: "DELETE" }),
};

export interface User {
  id: string;
  email: string;
  full_name: string;
  avatar_url?: string;
  role: string;
  is_active: boolean;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: User;
}

export interface Goal {
  id: string;
  project_id: string;
  owner_id: string;
  title: string;
  description?: string;
  status: string;
  priority: string;
  progress: number;
  target_metric?: string;
  target_value?: number;
  current_value?: number;
  deadline?: string;
  execution_plan?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Task {
  id: string;
  goal_id: string;
  parent_task_id?: string;
  assigned_agent?: string;
  title: string;
  description?: string;
  task_type: string;
  status: string;
  priority: number;
  progress: number;
  output_data?: string;
  execution_order: number;
  dependencies?: string[];
  started_at?: string;
  completed_at?: string;
  created_at: string;
}

export interface Agent {
  id: string;
  name: string;
  agent_type: string;
  description?: string;
  status: string;
  model: string;
  capabilities?: string[];
  is_active: boolean;
  total_tasks: number;
  successful_tasks: number;
  failed_tasks: number;
  avg_response_time?: number;
  last_active_at?: string;
  created_at: string;
}

export interface MemoryItem {
  id: string;
  user_id?: string;
  session_id?: string;
  agent_id?: string;
  memory_type: string;
  key: string;
  content: string;
  summary?: string;
  importance_score: number;
  access_count: number;
  created_at: string;
}

export interface Report {
  id: string;
  goal_id?: string;
  organization_id: string;
  created_by: string;
  title: string;
  report_type: string;
  format: string;
  content: string;
  summary?: string;
  metrics?: Record<string, unknown>;
  recommendations?: string[];
  action_items?: unknown[];
  chart_data?: Record<string, unknown>;
  file_url?: string;
  created_at: string;
}

export interface DashboardData {
  metrics: {
    total_goals: number;
    active_goals: number;
    completed_goals: number;
    failed_goals: number;
    total_tasks: number;
    completed_tasks: number;
    in_progress_tasks: number;
    active_agents: number;
    working_agents: number;
    total_memories: number;
    recent_reports: number;
    avg_goal_progress: number;
    business_health_score: number;
    risk_alert_count: number;
  };
  goal_progress: Array<{ id: string; title: string; progress: number; status: string }>;
  agent_status: Array<{ name: string; type: string; status: string; total_tasks: number }>;
  recent_tasks: Array<{ id: string; title: string; status: string; agent?: string; goal_id: string }>;
  timeline: Array<{ id: string; title: string; status: string; timestamp: string }>;
  risk_alerts: Array<{ type: string; severity: string; message: string; task_id?: string; goal_id?: string }>;
  recommendations: string[];
  memory_insights: Array<{ key: string; summary: string; type: string; importance: number }>;
}
