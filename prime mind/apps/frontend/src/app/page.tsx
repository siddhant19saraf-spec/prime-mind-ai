"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Sparkles, Bot, Target, Brain, BarChart3, Shield, ArrowRight, CheckCircle } from "lucide-react";

const features = [
  {
    icon: Bot,
    title: "Multi-Agent AI Workforce",
    description: "13 specialist AI agents that collaborate autonomously to achieve your business goals",
  },
  {
    icon: Target,
    title: "Goal-Driven Execution",
    description: "Give one business objective and watch as it's automatically planned, executed, and evaluated",
  },
  {
    icon: Brain,
    title: "Long-Term Memory",
    description: "Persistent knowledge storage that learns from every interaction and outcome",
  },
  {
    icon: BarChart3,
    title: "Executive Reports",
    description: "Auto-generated executive summaries with metrics, insights, and actionable recommendations",
  },
  {
    icon: Shield,
    title: "Enterprise Security",
    description: "RBAC, JWT authentication, rate limiting, and OWASP-compliant security practices",
  },
  {
    icon: CheckCircle,
    title: "Quality Evaluation",
    description: "Built-in evaluation framework that measures accuracy, relevance, and completeness",
  },
];

const agents = [
  "Executive Agent", "Planner Agent", "Research Agent", "Finance Agent",
  "Sales Agent", "Marketing Agent", "Operations Agent", "Security Agent",
  "Knowledge Agent", "Memory Agent", "Evaluation Agent", "Reporting Agent",
  "Deployment Agent",
];

export default function LandingPage() {
  const router = useRouter();

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (token) {
      router.push("/dashboard");
    }
  }, [router]);

  return (
    <div className="min-h-screen">
      {/* Navigation */}
      <nav className="fixed top-0 z-50 w-full border-b bg-background/80 backdrop-blur-xl">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-6">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary">
              <Sparkles className="h-4 w-4 text-primary-foreground" />
            </div>
            <span className="font-semibold">PrimeMind AI</span>
          </div>
          <div className="flex items-center gap-4">
            <Link href="/login">
              <Button variant="ghost">Sign In</Button>
            </Link>
            <Link href="/register">
              <Button>Get Started</Button>
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="relative pt-32 pb-20 overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-b from-primary/5 via-transparent to-transparent" />
        <div className="mx-auto max-w-7xl px-6 text-center relative">
          <motion.div
            initial={{ opacity: 0, y: 40 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
          >
            <div className="inline-flex items-center rounded-full border bg-muted/50 px-4 py-1.5 text-sm mb-8">
              <Sparkles className="mr-2 h-4 w-4 text-primary" />
              The Autonomous Enterprise AI Operating System
            </div>
            <h1 className="text-5xl md:text-7xl font-bold tracking-tight mb-6">
              Your Business Goals.
              <br />
              <span className="gradient-text">Autonomously Executed.</span>
            </h1>
            <p className="text-lg text-muted-foreground max-w-2xl mx-auto mb-10">
              PrimeMind AI is not a chatbot. It is an autonomous AI workforce that understands,
              plans, executes, and evaluates your business objectives end-to-end.
            </p>
            <div className="flex items-center justify-center gap-4">
              <Link href="/register">
                <Button size="lg" className="h-12 px-8 text-base">
                  Start Free Trial <ArrowRight className="ml-2 h-4 w-4" />
                </Button>
              </Link>
              <Button size="lg" variant="outline" className="h-12 px-8 text-base">
                Watch Demo
              </Button>
            </div>
          </motion.div>

          {/* Agent Ticker */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.8 }}
            className="mt-16"
          >
            <p className="text-xs text-muted-foreground mb-4">YOUR AI WORKFORCE</p>
            <div className="flex flex-wrap justify-center gap-2">
              {agents.map((agent) => (
                <span
                  key={agent}
                  className="inline-flex items-center rounded-full border bg-background px-3 py-1 text-xs font-medium"
                >
                  {agent}
                </span>
              ))}
            </div>
          </motion.div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-20 border-t">
        <div className="mx-auto max-w-7xl px-6">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="text-center mb-16"
          >
            <h2 className="text-3xl font-bold mb-4">How It Works</h2>
            <p className="text-muted-foreground max-w-xl mx-auto">
              Give one business goal. PrimeMind AI handles everything else.
            </p>
          </motion.div>

          <div className="grid gap-8 md:grid-cols-3">
            {[
              { step: "01", title: "Define Goal", desc: "State your business objective in natural language" },
              { step: "02", title: "AI Orchestrates", desc: "Planner decomposes, agents execute in parallel" },
              { step: "03", title: "Get Results", desc: "Executive report with metrics, insights, and recommendations" },
            ].map((item) => (
              <motion.div
                key={item.step}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                className="text-center"
              >
                <div className="text-4xl font-bold text-primary/20 mb-4">{item.step}</div>
                <h3 className="text-lg font-semibold mb-2">{item.title}</h3>
                <p className="text-sm text-muted-foreground">{item.desc}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="py-20 border-t bg-muted/30">
        <div className="mx-auto max-w-7xl px-6">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="text-center mb-16"
          >
            <h2 className="text-3xl font-bold mb-4">Enterprise-Grade Platform</h2>
            <p className="text-muted-foreground max-w-xl mx-auto">
              Built with production-quality architecture and modern AI technology
            </p>
          </motion.div>

          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            {features.map((feature, i) => (
              <motion.div
                key={feature.title}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.05 }}
                className="rounded-xl border bg-card p-6 card-hover"
              >
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10 mb-4">
                  <feature.icon className="h-5 w-5 text-primary" />
                </div>
                <h3 className="font-semibold mb-2">{feature.title}</h3>
                <p className="text-sm text-muted-foreground">{feature.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20 border-t">
        <div className="mx-auto max-w-3xl px-6 text-center">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            whileInView={{ opacity: 1, scale: 1 }}
            viewport={{ once: true }}
          >
            <h2 className="text-3xl font-bold mb-4">
              Ready to automate your business operations?
            </h2>
            <p className="text-muted-foreground mb-8">
              Join the future of enterprise AI. Deploy your autonomous AI workforce today.
            </p>
            <Link href="/register">
              <Button size="lg" className="h-12 px-8 text-base">
                Get Started Free <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
            </Link>
          </motion.div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t py-8">
        <div className="mx-auto max-w-7xl px-6 text-center text-sm text-muted-foreground">
          <p>PrimeMind AI — The Autonomous Enterprise AI Operating System</p>
        </div>
      </footer>
    </div>
  );
}
