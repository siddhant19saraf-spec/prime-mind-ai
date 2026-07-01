"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { api } from "@/lib/api";
import { Search, Radio, FileText, Bot } from "lucide-react";
import Link from "next/link";

interface TimelineEntry {
  message_id: string;
  sender: string;
  receiver: string;
  task: string;
  status: string;
  confidence: number;
  timestamp: string;
}

interface LogEntry {
  id: string;
  level: string;
  source: string;
  message: string;
  agent_id?: string;
  trace_id?: string;
  duration_ms?: number;
  created_at: string;
}

const levelColors: Record<string, "info" | "warning" | "destructive" | "secondary"> = {
  info: "info", warning: "warning", error: "destructive", debug: "secondary", critical: "destructive",
};

export default function ObservabilityPage() {
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [timeline, setTimeline] = useState<TimelineEntry[]>([]);
  const [agentMetrics, setAgentMetrics] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"timeline" | "logs" | "agents">("timeline");

  useEffect(() => {
    Promise.all([
      api.get<LogEntry[]>("/observability/logs", { limit: "50" }),
      api.get<any[]>("/observability/agent-metrics"),
      api.get<TimelineEntry[]>("/observability/message-bus"),
    ]).then(([logsData, agentData, timelineData]) => {
      setLogs(logsData);
      setAgentMetrics(agentData);
      setTimeline(Array.isArray(timelineData) ? timelineData : []);
    }).catch(() => {}).finally(() => setLoading(false));
  }, []);

  const badgeVariant = (status: string): "success" | "info" | "secondary" => {
    if (status === "completed") return "success";
    if (status === "in_progress") return "info";
    return "secondary";
  };

  return (
    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">Observability Center</h1>
          <p className="text-sm text-muted-foreground">Live agent activity, logs, and performance metrics</p>
        </div>
        <div className="flex items-center gap-2 rounded-lg border p-1" role="tablist" aria-label="Observability tabs">
          {(["timeline", "logs", "agents"] as const).map((tab) => (
            <Button
              key={tab}
              variant={activeTab === tab ? "default" : "ghost"}
              size="sm"
              onClick={() => setActiveTab(tab)}
              className="text-xs"
              role="tab"
              aria-selected={activeTab === tab}
            >
              {tab === "timeline" && <Radio className="mr-1 h-3 w-3" />}
              {tab === "logs" && <FileText className="mr-1 h-3 w-3" />}
              {tab === "agents" && <Bot className="mr-1 h-3 w-3" />}
              {tab.charAt(0).toUpperCase() + tab.slice(1)}
            </Button>
          ))}
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Logs</CardTitle>
            <FileText className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{logs.length}+</div>
            <p className="text-xs text-muted-foreground">Across all agents</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active Agents</CardTitle>
            <Bot className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{agentMetrics.length}</div>
            <p className="text-xs text-muted-foreground">Monitoring performance</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Message Bus</CardTitle>
            <Radio className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{timeline.length}</div>
            <p className="text-xs text-muted-foreground">Active conversations</p>
          </CardContent>
        </Card>
      </div>

      {loading ? (
        <div className="space-y-3">
          {Array.from({ length: 8 }).map((_, i) => <Skeleton key={i} className="h-16" />)}
        </div>
      ) : (
        <>
          {activeTab === "timeline" && (
            <Card>
              <CardHeader>
                <CardTitle className="text-base flex items-center gap-2">
                  <Radio className="h-4 w-4" /> Live Agent Communication Timeline
                </CardTitle>
                <CardDescription>Real-time messages between AI agents</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-1">
                  {timeline.length === 0 ? (
                    <div className="text-center py-12 text-muted-foreground">
                      <Radio className="h-10 w-10 mx-auto mb-3 opacity-30" />
                      <p className="text-sm">No active conversations</p>
                      <p className="text-xs">Run a demo or create a goal to see agent communication</p>
                      <Link href="/demo"><Button variant="outline" size="sm" className="mt-3">Run Demo</Button></Link>
                    </div>
                  ) : (
                    timeline.map((entry) => (
                      <div key={entry.message_id} className="flex items-center gap-3 rounded-lg border p-3 text-sm">
                        <div className="flex h-8 w-8 items-center justify-center rounded-full bg-muted text-xs font-mono">
                          {entry.sender.charAt(0).toUpperCase()}
                        </div>
                        <div className="flex-1">
                          <div className="flex items-center gap-2">
                            <span className="font-medium">{entry.sender}</span>
                            <span className="text-muted-foreground">→</span>
                            <span className="font-medium">{entry.receiver}</span>
                            <Badge variant={badgeVariant(entry.status)} className="text-[10px]">
                              {entry.status}
                            </Badge>
                          </div>
                          <p className="text-xs text-muted-foreground">{entry.task}</p>
                        </div>
                        <div className="text-right text-xs text-muted-foreground">
                          <p>{new Date(entry.timestamp).toLocaleTimeString()}</p>
                          <p>conf: {entry.confidence.toFixed(2)}</p>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </CardContent>
            </Card>
          )}

          {activeTab === "logs" && (
            <Card>
              <CardHeader>
                <CardTitle className="text-base flex items-center gap-2">
                  <FileText className="h-4 w-4" /> System Logs
                </CardTitle>
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
                  <Input placeholder="Search logs..." className="pl-9 h-9 text-sm" aria-label="Search logs" />
                </div>
              </CardHeader>
              <CardContent>
                {logs.length === 0 ? (
                  <div className="text-center py-12 text-muted-foreground">
                    <p className="text-sm">No logs available</p>
                  </div>
                ) : (
                  <div className="space-y-1 font-mono text-xs">
                    {logs.map((log) => (
                      <div key={log.id} className="flex items-start gap-3 rounded px-2 py-1.5 hover:bg-muted/50">
                        <Badge variant={levelColors[log.level] || "secondary"} className="w-16 justify-center text-[10px]">
                          {log.level}
                        </Badge>
                        <span className="text-muted-foreground w-16 shrink-0">
                          {new Date(log.created_at).toLocaleTimeString()}
                        </span>
                        <span className="text-muted-foreground w-20 shrink-0">{log.source}</span>
                        {log.agent_id && <span className="text-primary w-24 shrink-0">[{log.agent_id}]</span>}
                        <span className="flex-1">{log.message}</span>
                        {log.duration_ms && <span className="text-muted-foreground w-16 text-right">{log.duration_ms}ms</span>}
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          )}

          {activeTab === "agents" && (
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
              {agentMetrics.length === 0 ? (
                <div className="col-span-full text-center py-12 text-muted-foreground">
                  <Bot className="h-10 w-10 mx-auto mb-3 opacity-30" />
                  <p className="text-sm">No agent metrics available</p>
                </div>
              ) : (
                agentMetrics.map((agent: any) => (
                  <Card key={agent.name}>
                    <CardHeader className="pb-3">
                      <div className="flex items-center justify-between">
                        <CardTitle className="text-sm flex items-center gap-2">
                          <Bot className="h-4 w-4" />
                          {agent.name}
                        </CardTitle>
                        <Badge variant={agent.status === "working" ? "success" : agent.status === "error" ? "destructive" : "secondary"}>
                          {agent.status}
                        </Badge>
                      </div>
                      <CardDescription className="text-xs">{agent.type}</CardDescription>
                    </CardHeader>
                    <CardContent>
                      <div className="grid grid-cols-2 gap-2 text-center text-xs">
                        <div className="rounded bg-muted/50 p-2">
                          <p className="text-muted-foreground">Tasks</p>
                          <p className="font-semibold">{agent.total_tasks}</p>
                        </div>
                        <div className="rounded bg-muted/50 p-2">
                          <p className="text-muted-foreground">Success</p>
                          <p className="font-semibold text-emerald-600">{agent.success_rate}%</p>
                        </div>
                      </div>
                      {agent.last_active && (
                        <p className="text-xs text-muted-foreground mt-2">
                          Last active: {new Date(agent.last_active).toLocaleString()}
                        </p>
                      )}
                    </CardContent>
                  </Card>
                ))
              )}
            </div>
          )}
        </>
      )}
    </motion.div>
  );
}
