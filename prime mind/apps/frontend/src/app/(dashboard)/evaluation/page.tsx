"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import { api } from "@/lib/api";
import { Activity, CheckCircle, XCircle } from "lucide-react";

interface Evaluation {
  id: string;
  goal_id: string;
  agent_id: string;
  metric: string;
  score: number;
  threshold: number;
  passed: boolean;
  details: string;
  created_at: string;
}

export default function EvaluationPage() {
  const [evaluations, setEvaluations] = useState<Evaluation[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get<Evaluation[]>("/evaluation").then(setEvaluations).catch(console.error).finally(() => setLoading(false));
  }, []);

  return (
    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Evaluation</h1>
        <p className="text-sm text-muted-foreground">Quality assessment and performance metrics</p>
      </div>

      {loading ? (
        <div className="space-y-3">
          {Array.from({ length: 4 }).map((_, i) => (
            <Skeleton key={i} className="h-20" />
          ))}
        </div>
      ) : evaluations.length === 0 ? (
        <Card>
          <CardContent className="flex flex-col items-center justify-center py-16">
            <Activity className="h-12 w-12 text-muted-foreground/50 mb-4" />
            <h3 className="text-lg font-medium">No evaluations yet</h3>
            <p className="text-sm text-muted-foreground">Evaluations run automatically when goals are processed</p>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-3">
          {evaluations.map((evalItem) => (
            <motion.div
              key={evalItem.id}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
            >
              <Card className="card-hover">
                <CardContent className="flex items-center gap-4 p-4">
                  <div className="flex items-center justify-center w-10 h-10 rounded-full bg-muted">
                    {evalItem.passed ? (
                      <CheckCircle className="h-5 w-5 text-emerald-500" />
                    ) : (
                      <XCircle className="h-5 w-5 text-red-500" />
                    )}
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-sm font-medium capitalize">{evalItem.metric}</span>
                      <Badge variant={evalItem.passed ? "success" : "destructive"}>
                        {evalItem.passed ? "Passed" : "Failed"}
                      </Badge>
                    </div>
                    <p className="text-xs text-muted-foreground">{evalItem.details || "No details"}</p>
                  </div>
                  <div className="text-right">
                    <div className="text-lg font-semibold">{(evalItem.score * 100).toFixed(0)}%</div>
                    <p className="text-xs text-muted-foreground">threshold: {(evalItem.threshold * 100).toFixed(0)}%</p>
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>
      )}
    </motion.div>
  );
}
