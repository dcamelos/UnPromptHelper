export default function Header() {
  return (
    <header className="mb-8">
      <div className="inline-flex items-center gap-3 mb-3">

        <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-violet-600 to-cyan-500 flex items-center justify-center text-xl shadow-lg">
          ✨
        </div>

        <div>

          <h1 className="text-3xl font-bold tracking-tight">
            UnPromptHelper
          </h1>

          <p className="text-sm text-gray-400">
            AI Prompt Engineering Assistant
          </p>

        </div>

      </div>
    </header>
  );
}