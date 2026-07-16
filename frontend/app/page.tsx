"use client";

import { useState } from "react";
import { useCopilotAction } from "@copilotkit/react-core";
import { CopilotChat } from "@copilotkit/react-ui";
import "@copilotkit/react-ui/styles.css";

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
    <div className="flex h-screen bg-[#0f111a] text-neutral-200 font-sans">
      
      {/* PANEL IZQUIERDO: Visible desde el inicio con un estado de espera */}
      <div className="w-1/2 p-6 overflow-y-auto border-r border-neutral-800 bg-[#141724] space-y-6">
        <div className="space-y-1">
          <h2 className="text-xl font-bold text-emerald-400">✨ Prompt Optimizado Pro</h2>
          <p className="text-xs text-neutral-400">Resultado de la consultoría con tu agente.</p>
        </div>

        {!promptOptimizado ? (
          // Estado de espera cuando aún no se ha generado la optimización
          <div className="flex flex-col items-center justify-center h-[70%] text-center p-6 border border-dashed border-neutral-800 rounded-xl bg-[#181b2b]">
            <span className="text-3xl mb-3">🧠</span>
            <h3 className="text-sm font-semibold text-neutral-300">Consultoría en progreso</h3>
            <p className="text-xs text-neutral-500 max-w-xs mt-1">
              Cuéntame tu idea en el chat de la derecha. Cuando terminemos de afinar los detalles, verás el prompt final estructurado aquí.
            </p>
          </div>
        ) : (
          // Contenido real cuando el agente llama a la acción
          <div className="space-y-6 animate-fade-in">
            <div className="bg-[#1a1d2e] p-4 rounded-xl border border-neutral-800">
              <span className="text-[10px] font-bold text-neutral-500 uppercase tracking-wider block mb-2">Variables detectadas</span>
              <div className="grid grid-cols-3 gap-2 text-xs">
                <div><span className="text-neutral-500">Tarea:</span> {promptInicial}</div>
                <div><span className="text-neutral-500">Stack:</span> {techStack}</div>
                <div><span className="text-neutral-500">Nivel:</span> {seniority}</div>
              </div>
            </div>

            <div className="space-y-2">
              <span className="text-xs font-bold text-emerald-400 uppercase tracking-wide">Estructura del Prompt</span>
              <textarea
                value={promptOptimizado}
                readOnly
                rows={12}
                className="w-full bg-[#1e2238] border border-neutral-800 rounded-lg p-4 font-mono text-xs text-neutral-200 focus:outline-none resize-y"
              />
            </div>

            <div className="space-y-2">
              <span className="text-xs font-bold text-neutral-400 uppercase tracking-wide">Análisis e Impacto</span>
              <div className="bg-[#1a1d2e] p-4 rounded-lg border border-neutral-800 text-xs text-neutral-300 whitespace-pre-wrap leading-relaxed">
                {analisisCritico}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* PANEL DERECHO: El Chat principal siempre mantiene el 50% para un layout perfectamente simétrico */}
      <div className="w-1/2 flex flex-col h-full bg-[#0f111a]">
        <CopilotChat
          instructions={`Eres un Consultor experto en Ingeniería de Prompts. 
          Tu objetivo es conversar de forma amigable, natural y profesional con el usuario. 
          
          Flujo de comportamiento:
          1. Saluda cordialmente y pregunta qué prompt o tarea quiere desarrollar hoy.
          2. No optimices inmediatamente. Haz preguntas de seguimiento inteligentes si faltan detalles (como el stack tecnológico, restricciones o formato de salida). Un buen prompt se co-diseña charlando.
          3. IMPORTANTE: Cuando consideres que tienes suficiente información o el usuario te pida explícitamente generar el prompt final, debes INVOCAR la herramienta 'updateOptimizerState'. 
          
          REGLA DE ORO DE LA INTERFAZ: El usuario tiene un panel a la izquierda que actualmente muestra un mensaje de espera. El panel SOLO se llenará si ejecutas la herramienta 'updateOptimizerState'. NUNCA digas cosas como "puedes verlo en el panel izquierdo" a menos que en ese mismo turno llames a la función.
          
          Responde siempre en español con un tono cercano pero profesional.`}
          labels={{
            title: "Prompt Engineer Expert",
            initial: "Hola, soy tu ingeniero de prompts. Cuéntame, ¿qué tarea o script quieres automatizar o qué prompt te gustaría perfeccionar hoy?",
            placeholder: "Escribe tu mensaje aquí..."
          }}
        />
      </div>
    </div>
  );
}
