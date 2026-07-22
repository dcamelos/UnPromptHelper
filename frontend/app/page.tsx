"use client";

import { useState } from "react";
import { useCopilotAction } from "@copilotkit/react-core";
import { CopilotChat } from "@copilotkit/react-ui";
import "@copilotkit/react-ui/styles.css";
import Header from "@/components/Header";
import ResultPanel from "@/components/ResultPanel";

export default function ChatPromptOptimizer() {
  const [promptInicial, setPromptInicial] = useState("");
  const [techStack, setTechStack] = useState("");
  const [seniority, setSeniority] = useState("");
  const [promptOptimizado, setPromptOptimizado] = useState("");
  const [analisisCritico, setAnalisisCritico] = useState("");

  // Acción que el agente llamará cuando decida consolidar el prompt optimizado
  useCopilotAction({
    name: "updateOptimizerState",
    description: "Actualiza la interfaz inyectando el prompt final optimizado y su análisis correspondiente.",
    parameters: [
      { name: "target_task", type: "string", required: true },
      { name: "tech_stack", type: "string", required: true },
      { name: "seniority", type: "string", required: true },
      { name: "prompt_optimizado", type: "string", required: true },
      { name: "analisis_critico", type: "string", required: true },
    ],
    handler: async (args) => {
      setPromptInicial(args.target_task);
      setTechStack(args.tech_stack);
      setSeniority(args.seniority);
      setPromptOptimizado(args.prompt_optimizado);
      setAnalisisCritico(args.analisis_critico);
    },
  });

  return (
  <main className="min-h-screen px-10 py-8">

    <Header />

    <div className="grid grid-cols-12 gap-8 h-[82vh]">

      {/* Panel izquierdo */}

      <section className="col-span-5">

        <ResultPanel
          promptInicial={promptInicial}
          techStack={techStack}
          seniority={seniority}
          promptOptimizado={promptOptimizado}
          analisisCritico={analisisCritico}
        />

      </section>

      {/* Panel derecho */}

      <section className="col-span-7">

        <div className="glass-card h-full overflow-hidden flex flex-col">

          <div className="px-8 py-6 border-b border-slate-800">

            <p className="text-violet-400 uppercase tracking-[0.3em] text-xs">

              AI CONSULTANT

            </p>

            <h2 className="text-2xl font-bold mt-2">

              Prompt Engineer

            </h2>

            <p className="text-gray-400 mt-2 text-sm">

              Vamos a diseñar un prompt profesional juntos.

            </p>

          </div>

          <div className="flex-1 overflow-hidden">

            <CopilotChat
              instructions={`Eres un Consultor experto en Ingeniería de Prompts.
Tu objetivo es conversar de forma amigable, natural y profesional con el usuario.

Flujo:
1. Saluda cordialmente y pregunta qué prompt o tarea quiere desarrollar hoy.
2. No optimices inmediatamente. Haz preguntas de seguimiento inteligentes si faltan detalles (como el stack tecnológico, restricciones o formato de salida). Un buen prompt se co-diseña charlando.
3. IMPORTANTE: Cuando consideres que tienes suficiente información o el usuario te pida explícitamente generar el prompt final, debes INVOCAR la herramienta 'updateOptimizerState'.

Nunca digas que el usuario puede ver el panel izquierdo sin ejecutar la acción.

Responde siempre en español con un tono cercano pero profesional.`}
              labels={{
                title: "Prompt Engineer",
                initial:
                  "👋 Hola, soy tu ingeniero de prompts. Cuéntame, ¿qué tarea o script quieres automatizar o qué prompt te gustaría perfeccionar hoy?",
                placeholder: "Escribe tu mensaje aquí..."
              }}
            />

          </div>

        </div>

      </section>

    </div>

  </main>
);
}
