"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import { Button } from "@/components/ui/button";
import { api, type DashboardData } from "@/lib/api";
import {
  Target, ListChecks, Bot, AlertTriangle, TrendingUp, Brain,
  FileText, Activity, Shield, PlayCircle, CheckCircle, XCircle,
  Clock, Network,
} from "lucide-react";
import Link from "next/link";

const container = { hidden: { opacity: 0 }, show: { opacity: 1, transition: { staggerChildren: 0.05 } } };
const item = { hidden: { opacity: 0, y: 20 }, show: { opacity: 1, y: 0 } };

const statusColors: Record<string, string> = {
  completed: "success", in_progress: "info", failed: "destructive",
  pending: "warning", planning: "info", idle: "secondary", working: "success",
  error: "destructive",
};

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get<DashboardData>("/dashboard").then(setData).catch(console.error).finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-8 w-64" />
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-32" />)}
        </div>
        <div className="grid gap-6 lg:grid-cols-2">
          <Skeleton className="h-80" />
          <Skeleton className="h-80" />
        </div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="flex h-[60vh] items-center justify-center">
        <div className="text-center">
          <h2 className="text-lg font-semibold">Unable to load dashboard</h2>
          <p className="text-sm text-muted-foreground">Check your connection and try again.</p>
        </div>
      </div>
    );
  }

  const { metrics } = data;

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">Command Center</h1>
          <p className="text-sm text-muted-foreground">Real-time AI workforce overview</p>
        </div>
        <div className="flex items-center gap-3">
          <Badge variant={metrics.business_health_score >= 70 ? "success" : "warning"} className="text-sm px-4 py-1.5">
            <Activity className="mr-1.5 h-3.5 w-3.5" />
            Health: {metrics.business_health_score}%
          </Badge>
          <Link href="/demo">
            <Button size="sm">
              <PlayCircle className="mr-1.5 h-4 w-4" /> Run Demo
            </Button>
          </Link>
        </div>
      </div>

      {/* KPI Cards */}
      <motion.div variants={item} className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card className="card-hover bg-gradient-to-br from-blue-500/5 to-transparent">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active Goals</CardTitle>
            <Target className="h-4 w-4 text-blue-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{metrics.active_goals}</div>
            <div className="flex items-center gap-2 text-xs text-muted-foreground">
              <CheckCircle className="h-3 w-3 text-emerald-500" />
              <span>{metrics.completed_goals} completed</span>
              <XCircle className="h-3 w-3 text-red-500 ml-1" />
              <span>{metrics.failed_goals} failed</span>
            </div>
          </CardContent>
        </Card>

        <Card className="card-hover bg-gradient-to-br from-emerald-500/5 to-transparent">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Tasks</CardTitle>
            <ListChecks className="h-4 w-4 text-emerald-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{metrics.in_progress_tasks}</div>
            <div className="flex items-center gap-1 text-xs text-muted-foreground">
              <Progress value={(metrics.completed_tasks / Math.max(metrics.total_tasks, 1)) * 100} className="h-1.5 w-24" />
              <span className="ml-2">{metrics.completed_tasks}/{metrics.total_tasks}</span>
            </div>
          </CardContent>
        </Card>

        <Card className="card-hover bg-gradient-to-br from-purple-500/5 to-transparent">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">AI Workforce</CardTitle>
            <Bot className="h-4 w-4 text-purple-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{metrics.working_agents}</div>
            <p className="text-xs text-muted-foreground">{metrics.active_agents} agents online</p>
          </CardContent>
        </Card>

        <Card className="card-hover bg-gradient-to-br from-amber-500/5 to-transparent">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Risk Alerts</CardTitle>
            <AlertTriangle className="h-4 w-4 text-amber-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{metrics.risk_alert_count}</div>
            <p className="text-xs text-muted-foreground">Requiring attention</p>
          </CardContent>
        </Card>
      </motion.div>

      {/* Main Grid */}
      <div className="grid gap-6 lg:grid-cols-3">
        {/* Goal Progress */}
        <motion.div variants={item} className="lg:col-span-2">
          <Card className="card-hover">
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle className="text-base">Goal Progress</CardTitle>
              <Link href="/goals">
                <Button variant="ghost" size="sm">View all</Button>
              </Link>
            </CardHeader>
            <CardContent className="space-y-4">
              {data.goal_progress.slice(0, 5).map((goal) => (
                <div key={goal.id} className="space-y-1.5">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <div className={`h-2 w-2 rounded-full ${
                        goal.status === "completed" ? "bg-emerald-500" :
                        goal.status === "in_progress" ? "bg-blue-500" :
                        goal.status === "failed" ? "bg-red-500" : "bg-amber-500"
                      }`} />
                      <span className="text-sm font-medium">{goal.title}</span>
                    </div>
                    <Badge variant={(statusColors[goal.status] || "secondary") as any}>
                      {goal.status.replace("_", " ")}
                    </Badge>
                  </div>
                  <Progress value={goal.progress} />
                  <span className="text-xs text-muted-foreground">{Math.round(goal.progress)}%</span>
                </div>
              ))}
              {data.goal_progress.length === 0 && (
                <div className="text-center py-8 text-muted-foreground">
                  <Target className="h-8 w-8 mx-auto mb-2 opacity-50" />
                  <p className="text-sm">No active goals</p>
                </div>
              )}
            </CardContent>
          </Card>
        </motion.div>

        {/* Agent Status */}
        <motion.div variants={item}>
          <Card className="card-hover">
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle className="text-base">Agent Status</CardTitle>
              <Link href="/workforce">
                <Button variant="ghost" size="sm">Manage</Button>
              </Link>
            </CardHeader>
            <CardContent className="space-y-3">
              {data.agent_status.map((agent) => (
                <div key={agent.name} className="flex items-center justify-between rounded-lg border p-2.5">
                  <div className="flex items-center gap-2.5">
                    <div className={`h-2.5 w-2.5 rounded-full ${
                      agent.status === "working" ? "bg-emerald-500 animate-pulse" :
                      agent.status === "idle" ? "bg-amber-500" :
                      agent.status === "error" ? "bg-red-500" : "bg-muted"
                    }`} />
                    <div>
                      <p className="text-sm font-medium">{agent.name}</p>
                      <p className="text-xs text-muted-foreground">{agent.type}</p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-semibold">{agent.total_tasks}</p>
                    <p className="text-xs text-muted-foreground">tasks</p>
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>
        </motion.div>
      </div>

      {/* Bottom Grid */}
      <div className="grid gap-6 lg:grid-cols-3">
        {/* Recent Tasks */}
        <motion.div variants={item} className="lg:col-span-2">
          <Card className="card-hover">
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle className="text-base">Recent Tasks</CardTitle>
              <Link href="/tasks">
                <Button variant="ghost" size="sm">View all</Button>
              </Link>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                {data.recent_tasks.slice(0, 5).map((task) => (
                  <div key={task.id} className="flex items-center justify-between rounded-lg border p-3 transition-colors hover:bg-muted/50">
                    <div className="flex items-center gap-3">
                      <div className={`h-8 w-8 rounded-lg flex items-center justify-center ${
                        task.status === "completed" ? "bg-emerald-100 dark:bg-emerald-900/30" :
                        task.status === "failed" ? "bg-red-100 dark:bg-red-900/30" :
                        "bg-muted"
                      }`}>
                        {task.status === "completed" ? <CheckCircle className="h-4 w-4 text-emerald-600" /> :
                         task.status === "failed" ? <XCircle className="h-4 w-4 text-red-600" /> :
                         <Clock className="h-4 w-4 text-muted-foreground" />}
                      </div>
                      <div>
                        <p className="text-sm font-medium">{task.title}</p>
                        <p className="text-xs text-muted-foreground">{task.agent || "Unassigned"}</p>
                      </div>
                    </div>
                    <Badge variant={(statusColors[task.status] || "secondary") as any}>
                      {task.status.replace("_", " ")}
                    </Badge>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </motion.div>

        {/* Recommendations */}
        <motion.div variants={item}>
          <Card className="card-hover">
            <CardHeader>
              <CardTitle className="text-base">Recommendations</CardTitle>
              <CardDescription>AI-generated insights</CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              {data.recommendations.map((rec, i) => (
                <div key={i} className="flex gap-3 rounded-lg bg-muted/50 p-3">
                  <TrendingUp className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
                  <p className="text-sm">{rec}</p>
                </div>
              ))}
            </CardContent>
          </Card>
        </motion.div>
      </div>

      {/* Memory Insights & Risk Alerts */}
      <div className="grid gap-6 lg:grid-cols-2">
        <motion.div variants={item}>
          <Card className="card-hover">
            <CardHeader>
              <CardTitle className="text-base flex items-center gap-2">
                <Brain className="h-4 w-4" /> Memory Insights
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {data.memory_insights.map((m, i) => (
                <div key={i} className="flex items-start gap-3 rounded-lg border p-3">
                  <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-purple-100 dark:bg-purple-900/30">
                    <Brain className="h-4 w-4 text-purple-600" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium truncate">{m.key}</p>
                    <p className="text-xs text-muted-foreground line-clamp-2">{m.summary}</p>
                    <div className="flex items-center gap-2 mt-1">
                      <Badge variant="secondary" className="text-[10px]">{m.type}</Badge>
                      <span className="text-[10px] text-muted-foreground">importance: {m.importance.toFixed(2)}</span>
                    </div>
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>
        </motion.div>

        <motion.div variants={item}>
          <Card className="card-hover">
            <CardHeader>
              <CardTitle className="text-base flex items-center gap-2">
                <Shield className="h-4 w-4" /> Risk Alerts
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {data.risk_alerts.map((alert, i) => (
                <div key={i} className={`flex items-start gap-3 rounded-lg border p-3 ${
                  alert.severity === "critical" ? "border-red-200 dark:border-red-900/50 bg-red-50 dark:bg-red-950/20" :
                  alert.severity === "high" ? "border-amber-200 dark:border-amber-900/50 bg-amber-50 dark:bg-amber-950/20" :
                  "border-border"
                }`}>
                  <AlertTriangle className={`mt-0.5 h-4 w-4 shrink-0 ${
                    alert.severity === "critical" ? "text-red-500" :
                    alert.severity === "high" ? "text-amber-500" : "text-muted-foreground"
                  }`} />
                  <div>
                    <p className="text-sm font-medium">{alert.message}</p>
                    <p className="text-xs text-muted-foreground">Severity: {alert.severity}</p>
                  </div>
                </div>
              ))}
              {data.risk_alerts.length === 0 && (
                <div className="text-center py-8 text-muted-foreground">
                  <Shield className="h-8 w-8 mx-auto mb-2 opacity-50" />
                  <p className="text-sm">No risk alerts</p>
                </div>
              )}
            </CardContent>
          </Card>
        </motion.div>
      </div>

      {/* Quick Actions */}
      <motion.div variants={item}>
        <Card className="card-hover">
          <CardHeader>
            <CardTitle className="text-base">Quick Actions</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-3">
            <Link href="/goals"><Button variant="outline" size="sm"><Target className="mr-1.5 h-4 w-4" /> New Goal</Button></Link>
            <Link href="/demo"><Button variant="outline" size="sm"><PlayCircle className="mr-1.5 h-4 w-4" /> Run Demo</Button></Link>
            <Link href="/observability"><Button variant="outline" size="sm"><Activity className="mr-1.5 h-4 w-4" /> Observability</Button></Link>
            <Link href="/reports"><Button variant="outline" size="sm"><FileText className="mr-1.5 h-4 w-4" /> Reports</Button></Link>
            <Link href="/knowledge"><Button variant="outline" size="sm"><Network className="mr-1.5 h-4 w-4" /> Knowledge Graph</Button></Link>
          </CardContent>
        </Card>
      </motion.div>
    </motion.div>
  );
}
