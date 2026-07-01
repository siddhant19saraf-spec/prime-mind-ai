"use client";

import { motion } from "framer-motion";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Network, Search } from "lucide-react";

export default function KnowledgePage() {
  return (
    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Knowledge Graph</h1>
        <p className="text-sm text-muted-foreground">Explore connections between goals, tasks, and insights</p>
      </div>

      <div className="relative">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
        <Input placeholder="Search knowledge graph..." className="pl-9" />
      </div>

      <Card>
        <CardContent className="flex flex-col items-center justify-center py-16">
          <Network className="h-16 w-16 text-muted-foreground/30 mb-4" />
          <h3 className="text-lg font-medium">Knowledge Graph Visualization</h3>
          <p className="text-sm text-muted-foreground text-center max-w-md">
            Interactive graph showing relationships between goals, tasks, agents, memories, and insights.
            Will render with D3.js or vis-network.
          </p>
        </CardContent>
      </Card>
    </motion.div>
  );
}
