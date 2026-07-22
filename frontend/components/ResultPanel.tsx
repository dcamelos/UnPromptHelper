type Props = {
  promptInicial: string;
  techStack: string;
  seniority: string;
  promptOptimizado: string;
  analisisCritico: string;
};

export default function ResultPanel({
  promptInicial,
  techStack,
  seniority,
  promptOptimizado,
  analisisCritico,
}: Props) {
  const copiarPrompt = async () => {
    if (!promptOptimizado) return;

    await navigator.clipboard.writeText(promptOptimizado);
  };

  if (!promptOptimizado) {
    return (
      <div className="glass-card h-full p-8 flex flex-col justify-center items-center text-center fade-up">

        <div className="text-6xl mb-6">
          ✨
        </div>

        <h2 className="text-2xl font-bold mb-3">
          Listo para crear tu prompt
        </h2>

        <p className="text-gray-400 max-w-md leading-relaxed">
          Describe tu idea en el chat.  
          Haré preguntas inteligentes de seguimiento hasta que creemos 
          un prompt profesional listo para Gemini, ChatGPT o Claude.
        </p>

      </div>
    );
  }

  return (
    <div className="glass-card h-full p-8 overflow-auto fade-up">

      <div className="flex justify-between items-center mb-8">

        <div>

          <p className="text-violet-400 text-sm uppercase tracking-widest">
            Prompt Generado
          </p>

          <h2 className="text-3xl font-bold mt-2">
            Optimización completa
          </h2>

        </div>

        <button
          onClick={copiarPrompt}
          className="primary-button px-5 py-3 text-sm font-medium"
        >
          📋 Copiar prompt
        </button>

      </div>

      {/* Variables */}

      <section className="mb-8">

    <h3 className="text-violet-300 font-semibold mb-4">
        📋 Resumen de la solicitud
    </h3>

    <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 space-y-6">

        <div>

            <p className="text-xs uppercase tracking-widest text-gray-500 mb-2">
                Objetivo
            </p>

            <p className="text-lg font-medium leading-relaxed">
                {promptInicial}
            </p>

        </div>

        <div className="border-t border-slate-800 pt-5">

            <p className="text-xs uppercase tracking-widest text-gray-500 mb-3">
                Detalles identificados
            </p>

            <div className="space-y-3 text-gray-300">

                <div className="flex gap-2">
                    <span className="font-medium text-violet-300">
                        Contexto:
                    </span>

                    <span>{techStack || "No especificado"}</span>
                </div>

                <div className="flex gap-2">
                    <span className="font-medium text-violet-300">
                        Nivel de complejidad:
                    </span>

                    <span>{seniority || "No especificado"}</span>
                </div>

            </div>

        </div>

    </div>

</section>

      {/* Prompt */}

      <section className="mb-8">

        <h3 className="font-semibold mb-3 text-violet-300">
          Prompt optimizado
        </h3>

        <pre className="bg-slate-950 border border-slate-800 rounded-2xl p-6 overflow-auto text-sm leading-7 whitespace-pre-wrap">

{promptOptimizado}

        </pre>

      </section>

      {/* Analysis */}

      <section>

        <h3 className="font-semibold mb-3 text-cyan-300">
          Análisis del prompt
        </h3>

        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 leading-8 text-gray-300">

          {analisisCritico}

        </div>

      </section>

    </div>
  );
}

function InfoCard({
  title,
  value,
  icon,
}: {
  title: string;
  value: string;
  icon: string;
}) {
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5">

      <div className="text-2xl mb-3">
        {icon}
      </div>

      <p className="text-xs uppercase tracking-widest text-gray-500">

        {title}

      </p>

      <p className="mt-2 font-medium">

        {value || "-"}

      </p>

    </div>
  );
}