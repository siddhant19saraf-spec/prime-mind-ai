"use client";

import { motion } from "framer-motion";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Separator } from "@/components/ui/separator";
import { Settings, User, Bell, Shield, Key } from "lucide-react";

const sections = [
  { icon: User, label: "Profile", description: "Manage your account settings" },
  { icon: Bell, label: "Notifications", description: "Configure notification preferences" },
  { icon: Shield, label: "Security", description: "Security settings and API keys" },
  { icon: Key, label: "API Keys", description: "Manage integration API keys" },
];

export default function SettingsPage() {
  return (
    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Settings</h1>
        <p className="text-sm text-muted-foreground">Manage your PrimeMind AI configuration</p>
      </div>

      {sections.map((section) => (
        <Card key={section.label} className="card-hover">
          <CardHeader>
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-muted">
                <section.icon className="h-5 w-5" />
              </div>
              <div>
                <CardTitle className="text-base">{section.label}</CardTitle>
                <CardDescription>{section.description}</CardDescription>
              </div>
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            {section.label === "Profile" && (
              <div className="grid gap-4 md:grid-cols-2">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Full Name</label>
                  <Input placeholder="Your name" />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">Email</label>
                  <Input placeholder="email@example.com" type="email" />
                </div>
              </div>
            )}
            <Button variant="outline" size="sm">Save Changes</Button>
          </CardContent>
        </Card>
      ))}
    </motion.div>
  );
}
