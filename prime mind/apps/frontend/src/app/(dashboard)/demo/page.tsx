"use client";

import { useState, useEffect, useCallback } from "react";
import { motion } from "framer-motion";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";
import {
  PlayCircle, StopCircle, Bot, CheckCircle, XCircle,
  Radio, ArrowRight, Sparkles, Activity,
} from "lucide-react";
import { toast } from "sonner";

const agentAvatars: Record<string, string> = {
  executive: "🎯", planner: "📋", research: "🔍", finance: "💰",
  operations: "⚙️", evaluation: "✅", reporting: "📊", memory: "🧠",
};

export default function DemoPage() {
  const [running, setRunning] = useState(false);
  const [goalId, setGoalId] = useState<string | null>(null);
  const [status, setStatus] = useState<any>(null);
  const [polling, setPolling] = useState(false);
  const [objective, setObjective] = useState("Reduce operational costs by 20% while improving customer satisfaction");
  const [timedOut, setTimedOut] = useState(false);

  const pollStatus = useCallback(async (id: string) => {
    try {
      const data = await api.get<any>(`/demo/status/${id}`);
      setStatus(data);
      if (data.status === "completed" || data.status === "failed") {
        setPolling(false);
        setRunning(false);
        if (data.status === "completed") toast.success("Demo completed successfully!");
        else toast.error("Demo completed with failures");
      }
    } catch (e) {
      console.error(e);
    }
  }, []);

  useEffect(() => {
    if (polling && goalId) {
      const interval = setInterval(() => pollStatus(goalId), 1500);
      return () => clearInterval(interval);
    }
  }, [polling, goalId, pollStatus]);

  useEffect(() => {
    if (polling) {
      const timeout = setTimeout(() => {
        setPolling(false);
        setRunning(false);
        setTimedOut(true);
        toast.info("Execution is still running — check the dashboard for updates");
      }, 60000);
      return () => clearTimeout(timeout);
    }
  }, [polling]);

  const handleStart = async () => {
    setRunning(true);
    setGoalId(null);
    setStatus(null);
    setTimedOut(false);
    try {
      const result = await api.post<any>("/demo/run", { objective });
      setGoalId(result.goal_id);
      setPolling(true);
      toast.success("Demo workflow initiated!");
    } catch (e: any) {
      toast.error(e.message || "Failed to start demo");
      setRunning(false);
    }
  };

  const handleStop = () => {
    setPolling(false);
    setRunning(false);
  };

  return (
    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">AI Workforce Demo</h1>
          <p className="text-sm text-muted-foreground">Watch autonomous agents collaborate in real-time</p>
        </div>
      </div>

      {/* API Key Warning */}
      {!running && !status && (
        <Card className="border-amber-200 bg-amber-50 dark:bg-amber-950/20 dark:border-amber-800">
          <CardContent className="p-4 flex items-center gap-3">
            <Badge variant="outline" className="border-amber-400 text-amber-700 dark:text-amber-400 shrink-0">INFO</Badge>
            <p className="text-sm text-amber-800 dark:text-amber-300">
              Agent execution requires <code className="text-xs bg-amber-100 dark:bg-amber-900 px-1 rounded">GOOGLE_API_KEY</code> to be configured in your environment.
            </p>
          </CardContent>
        </Card>
      )}

      {/* Objective Input */}
      <Card className="card-hover bg-gradient-to-br from-primary/5 to-transparent">
        <CardContent className="p-6">
          <div className="flex items-start gap-4">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-primary/10">
              <Sparkles className="h-5 w-5 text-primary" />
            </div>
            <div className="flex-1 space-y-3">
              <div>
                <p className="text-sm font-medium">Business Objective</p>
                {running ? (
                  <p className="text-2xl font-bold mt-1">{objective}</p>
                ) : (
                  <textarea
                    value={objective}
                    onChange={(e) => setObjective(e.target.value)}
                    placeholder="e.g. Reduce operational costs by 20% while improving customer satisfaction"
                    className="mt-1 flex w-full rounded-md border border-input bg-transparent px-3 py-2 text-sm shadow-sm placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring min-h-[60px]"
                  />
                )}
              </div>
              <div className="flex items-center gap-3 flex-wrap">
                {!running ? (
                  <>
                    <Button onClick={handleStart} size="lg" className="h-11">
                      <PlayCircle className="mr-2 h-5 w-5" /> Start Autonomous Execution
                    </Button>
                    {goalId && (
                      <a href="/goals">
                        <Button variant="outline" size="lg" className="h-11">View on Dashboard</Button>
                      </a>
                    )}
                  </>
                ) : (
                  <Button onClick={handleStop} variant="destructive" size="lg" className="h-11">
                    <StopCircle className="mr-2 h-5 w-5" /> Stop
                  </Button>
                )}
                <Badge variant={running ? "success" : "secondary"} className="text-xs px-3 py-1">
                  {running ? "LIVE" : "READY"}
                </Badge>
              </div>
              {timedOut && (
                <p className="text-xs text-amber-600 dark:text-amber-400">
                  Execution is still running — check the dashboard for updates.
                </p>
              )}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Workflow Visualization */}
      <div className="grid gap-6 lg:grid-cols-3">
        {/* Agent Timeline */}
        <div className="lg:col-span-2">
          <Card className="card-hover">
            <CardHeader>
              <CardTitle className="text-base flex items-center gap-2">
                <Radio className="h-4 w-4" /> Agent Communication Timeline
                {running && <span className="flex h-2 w-2 rounded-full bg-emerald-500 animate-pulse" />}
              </CardTitle>
              <CardDescription>Real-time messages between autonomous agents</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-1">
                {status?.timeline?.length > 0 ? (
                  status.timeline.map((entry: any, i: number) => (
                    <motion.div
                      key={entry.message_id}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: i * 0.05 }}
                      className="flex items-center gap-3 rounded-lg border p-3"
                    >
                      <div className="flex h-8 w-8 items-center justify-center rounded-full bg-muted text-sm">
                        {agentAvatars[entry.sender] || "🤖"}
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2">
                          <span className="text-sm font-medium capitalize">{entry.sender}</span>
                          <ArrowRight className="h-3 w-3 text-muted-foreground" />
                          <span className="text-sm font-medium capitalize">{entry.receiver}</span>
                          <Badge variant={entry.status === "completed" ? "success" : entry.status === "in_progress" ? "info" : "secondary"} className="text-[10px]">
                            {entry.status}
                          </Badge>
                        </div>
                        <p className="text-xs text-muted-foreground truncate">{entry.task}</p>
                      </div>
                      <div className="text-right text-xs text-muted-foreground shrink-0">
                        <p>{new Date(entry.timestamp).toLocaleTimeString()}</p>
                        <p className={entry.confidence >= 0.7 ? "text-emerald-600" : "text-amber-600"}>
                          {(entry.confidence * 100).toFixed(0)}%
                        </p>
                      </div>
                    </motion.div>
                  ))
                ) : (
                  <div className="text-center py-16 text-muted-foreground">
                    <Radio className="h-12 w-12 mx-auto mb-3 opacity-30" />
                    <p className="text-sm font-medium">
                      {running ? "Waiting for agent activity" : "Ready to orchestrate your workforce"}
                    </p>
                    <p className="text-xs mt-1">
                      {running
                        ? "Agent messages will appear here in real-time"
                        : "Define an objective above and start execution to see autonomous agents collaborate"}
                    </p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Status Panel */}
        <div className="space-y-6">
          {/* Overall Progress */}
          <Card className="card-hover">
            <CardHeader className="pb-3">
              <CardTitle className="text-base flex items-center gap-2">
                <Activity className="h-4 w-4" /> Execution Progress
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="text-center">
                <div className="text-4xl font-bold">{status ? Math.round(status.progress) : 0}%</div>
                <p className="text-xs text-muted-foreground mt-1">
                  {status ? status.status.replace("_", " ") : "Not started"}
                </p>
              </div>
              <Progress value={status?.progress || 0} className="h-3" />
              <div className="grid grid-cols-2 gap-3 text-center">
                <div className="rounded-lg bg-muted/50 p-3">
                  <CheckCircle className="h-5 w-5 mx-auto mb-1 text-emerald-500" />
                  <p className="text-lg font-bold">{status?.completed_tasks || 0}</p>
                  <p className="text-xs text-muted-foreground">Completed</p>
                </div>
                <div className="rounded-lg bg-muted/50 p-3">
                  <XCircle className="h-5 w-5 mx-auto mb-1 text-red-500" />
                  <p className="text-lg font-bold">{status?.failed_tasks || 0}</p>
                  <p className="text-xs text-muted-foreground">Failed</p>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Agent Activity Summary */}
          <Card className="card-hover">
            <CardHeader className="pb-3">
              <CardTitle className="text-base flex items-center gap-2">
                <Bot className="h-4 w-4" /> Agents Involved
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              {["executive", "planner", "research", "finance", "operations", "evaluation", "reporting", "memory"].map((agent) => {
                const isActive = status?.timeline?.some((t: any) => t.sender === agent || t.receiver === agent);
                return (
                  <div key={agent} className="flex items-center gap-2 text-sm">
                    <div className={`h-2 w-2 rounded-full ${isActive ? "bg-emerald-500 animate-pulse" : "bg-muted"}`} />
                    <span className="capitalize">{agent}</span>
                    {isActive && <Badge variant="success" className="text-[10px] ml-auto">Active</Badge>}
                  </div>
                );
              })}
            </CardContent>
          </Card>
        </div>
      </div>
    </motion.div>
  );
}
