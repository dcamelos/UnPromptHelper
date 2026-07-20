#prompt-agent/agent.py
import os
from typing import Annotated, List, Literal, Optional, Sequence
from copilotkit import CopilotKitState
from dotenv import load_dotenv
from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field

load_dotenv()

MODEL = "gemini-3.1-flash-lite"
llm = ChatGoogleGenerativeAI(model=MODEL, google_api_key=os.getenv("GOOGLE_API_KEY"))

# ==========================================
# 1. ESQUEMAS PYDANTIC (Alineados con el Front)
# ==========================================

class UpdateOptimizerStateArgs(BaseModel):
    """Estructura exacta que espera el useCopilotAction del Frontend"""
    target_task: str = Field(description="La tarea u objetivo principal del prompt.")
    tech_stack: str = Field(description="El stack tecnológico detectado o relevante (ej: 'React, Python' o 'Ninguno').")
    seniority: str = Field(description="El nivel de seniority o experiencia esperado para la respuesta (ej: 'Senior', 'Junior').")
    prompt_optimizado: str = Field(description="El texto final y pulido del prompt estructurado.")
    analisis_critico: str = Field(description="Resumen de las mejoras introducidas y por qué es superior.")

class PromptImprovement(BaseModel):
    technique_used: str = Field(description="Nombre de la técnica aplicada.")
    explanation: str = Field(description="Explicación de por qué esta técnica mejora el prompt.")
    impact: Literal["Low", "Medium", "High"] = Field(description="Impacto esperado.")

class OptimizedPromptResult(BaseModel):
    optimized_prompt: str = Field(description="Prompt completamente optimizado.")
    title: str = Field(description="Nombre corto del propósito del prompt.")
    tech_stack: str = Field(description="Stack tecnológico detectado o relevante (ej: 'React, Python' o 'Genérico').")
    seniority: str = Field(description="Nivel de seniority esperado para la respuesta (ej: 'Senior', 'Junior').")
    improvements: List[PromptImprovement]
    recommendations: List[str] = Field(description="Recomendaciones adicionales.")

class PromptCriterion(BaseModel):
    criterion: Literal["Clarity", "Context", "Specificity", "Constraints", "Output Format", "Role Definition"]
    score: int = Field(ge=0, le=10, description="Puntaje del criterio.")
    explanation: str = Field(description="Justificación.")

class PromptEvaluation(BaseModel):
    overall_score: int = Field(ge=0, le=100, description="Calificación global del prompt.")
    strengths: List[str] = Field(description="Aspectos positivos.")
    weaknesses: List[str] = Field(description="Aspectos negativos.")
    missing_elements: List[str] = Field(description="Elementos faltantes.")
    criteria: List[PromptCriterion]

class PromptIntent(BaseModel):
    intent: Literal["optimize_prompt", "modify_prompt", "evaluate_prompt", "missing_info", "chat"]
    target_task: Optional[str] = Field(None, description="La tarea u objetivo del prompt.")
    missing: Optional[str] = Field(None, description="Qué falta para poder trabajar.")
    modification: Optional[str] = Field(None, description="Cambio específico solicitado.")

# ==========================================
# 2. DEFINICIÓN DEL ESTADO
# ==========================================

class PromptAgentState(CopilotKitState):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    target_task: Optional[str] = None
    current_prompt: Optional[str] = None  
    improvements_log: List[dict] = Field(default_factory=list)   
    intent: Optional[str] = None
    missing: Optional[str] = None
    modification: Optional[str] = None
    evaluation_score: int = 0
    feedback_notes: Optional[str] = None
    iterations: int = 0  # Control para evitar bucles infinitos
    tech_stack: Optional[str] = None
    seniority: Optional[str] = None

classifier = llm.with_structured_output(PromptIntent)
optimizer = llm.with_structured_output(OptimizedPromptResult)
evaluator = llm.with_structured_output(PromptEvaluation)

# ==========================================
# 3. PROMPTS DEL SISTEMA REENFOCADOS
# ==========================================

CLASSIFY_SYSTEM_PROMPT = (
    "Eres un clasificador experto de un asistente de Ingeniería de Prompts.\n"
    "Tarea actual detectada: {target_task}\n"
    "Existe un prompt activo en memoria: {has_prompt}\n\n"
    "Conversación hasta ahora:\n{history}\n\n"
    "Clasifica la última intención del usuario con precisión."
)

OPTIMIZE_SYSTEM_PROMPT = (
    "Eres un Ingeniero de Prompts de Élite. Diseña un prompt profesional utilizando frameworks robustos "
    "(Rol, Contexto, Instrucción, Restricciones) enfocado en la tarea: '{target_task}'.\n"
    "Si te proveen notas de feedback/evaluación previas, úsalas obligatoriamente para corregir los errores del prompt anterior.\n"
    "Feedback previo: {feedback}"
)

EVALUATE_SYSTEM_PROMPT = (
    "Eres un Crítico Experto y Auditor de Prompts. Tu trabajo es evaluar rigurosamente el prompt generado.\n"
    "Sé estricto con los criterios de claridad, contexto, especificidad, restricciones y formato de salida.\n"
    "Si el prompt es genérico o carece de instrucciones claras, castiga el puntaje global."
)

# ==========================================
# 4. NODOS DEL GRAFO
# ==========================================

def classify_node(state: PromptAgentState) -> dict:
    humans = [m for m in state["messages"] if isinstance(m, HumanMessage)]
    if not humans:
        return {"intent": "chat"}

    # Si el último mensaje es un ToolMessage, este run viene del resultado de una
    # tool del frontend (updateOptimizerState), no de un mensaje nuevo del usuario.
    # Cortamos aquí para no volver a clasificar/optimizar/evaluar sin necesidad.
    if isinstance(state["messages"][-1], ToolMessage):
        return {"intent": "chat"}

    user_msg = humans[-1].content.lower()
    history_summary = "\n".join(f"{type(m).__name__}: {m.content}" for m in state["messages"][-6:])
    
    result: PromptIntent = classifier.invoke([
        SystemMessage(content=CLASSIFY_SYSTEM_PROMPT.format(
            target_task=state.get("target_task") or "Ninguna",
            has_prompt=bool(state.get("current_prompt")),
            history=history_summary
        )),
        HumanMessage(content=humans[-1].content),
    ])

    intent_detectado = result.intent
    user_message_count = sum(1 for m in state["messages"] if isinstance(m, HumanMessage))
    
    if intent_detectado == "optimize_prompt" and user_message_count < 3:
        palabras_cierre = ["genera ya", "no quiero detallar", "así está bien", "listo", "finaliza"]
        if not any(palabra in user_msg for palabra in palabras_cierre):
            intent_detectado = "chat"

    return {
        "target_task": result.target_task or state.get("target_task"),
        "intent": intent_detectado,
        "missing": result.missing,
        "modification": result.modification,
        "iterations": state.get("iterations", 0)
    }

def optimize_node(state: PromptAgentState) -> dict:
    humans = [m for m in state["messages"] if isinstance(m, HumanMessage)]
    user_input = humans[-1].content if humans else ""
    
    feedback = state.get("feedback_notes") or "Ninguna, esta es la primera iteración."
    prompt_previo = f"\nPrompt anterior a mejorar: {state.get('current_prompt')}" if state.get("current_prompt") else ""

    result: OptimizedPromptResult = optimizer.invoke([
        SystemMessage(content=OPTIMIZE_SYSTEM_PROMPT.format(
            target_task=state["target_task"],
            feedback=f"{feedback} {prompt_previo}"
        )),
        HumanMessage(content=f"Requerimiento original: {user_input}"),
    ])

    return {
        "current_prompt": result.optimized_prompt,
        "improvements_log": [imp.model_dump() for imp in result.improvements],
        "tech_stack": result.tech_stack,
        "seniority": result.seniority,
        "iterations": state.get("iterations", 0) + 1
    }

def evaluate_node(state: PromptAgentState) -> dict:
    prompt_to_test = state.get("current_prompt") or ""
    
    result: PromptEvaluation = evaluator.invoke([
        SystemMessage(content=EVALUATE_SYSTEM_PROMPT),
        HumanMessage(content=f"Evalúa este prompt de forma estricta:\n{prompt_to_test}")
    ])
    
    feedback_str = f"Puntaje Obtenido: {result.overall_score}/100. Debilidades: {', '.join(result.weaknesses)}. Faltó: {', '.join(result.missing_elements)}"
    
    return {
        "evaluation_score": result.overall_score,
        "feedback_notes": feedback_str
    }

def modify_node(state: PromptAgentState) -> dict:
    system_mod = (
        f"Modifica el siguiente prompt actual incorporando estrictamente este cambio: {state.get('modification')}\n"
        f"Prompt actual:\n{state.get('current_prompt')}"
    )
    result: OptimizedPromptResult = optimizer.invoke([
        SystemMessage(content=system_mod),
        HumanMessage(content="Aplica la modificación solicitada.")
    ])
    return {
        "current_prompt": result.optimized_prompt,
        "improvements_log": [imp.model_dump() for imp in result.improvements],
        "tech_stack": result.tech_stack,
        "seniority": result.seniority,
        "iterations": state.get("iterations", 0) + 1
    }

def ask_node(state: PromptAgentState) -> dict:
    missing_detail = state.get("missing") or "el objetivo principal de tu prompt"
    reply = f"¡Perfecto! Para ayudarte a construir el mejor prompt posible, ¿podrías decirme {missing_detail}?"
    return {"messages": [AIMessage(content=reply)]}

def respond_node(state: PromptAgentState) -> dict:
    # Si la última respuesta ya fue procesada o viene de una herramienta, salimos limpios.
    if state["messages"] and isinstance(state["messages"][-1], ToolMessage):
        return {}

    intent = state.get("intent", "chat")

    # --- FLUJO DE CHAT / NEGOCIACIÓN ---
    if intent == "chat" or not state.get("current_prompt"):
        chat_system_prompt = SystemMessage(content=(
            "Eres un consultor de Ingeniería de Prompts detallista y conversacional. "
            "REGLA DE ORO: Está prohibido escribir o estructurar el prompt final en este chat. "
            "Tu único objetivo actual es entrevistar al usuario. "
            "Si el usuario te da una tarea general (ej. 'limpiar un CSV'), no le des la solución todavía. "
            "En su lugar, mantén una charla fluida y hazle UNA o DOS preguntas clave por mensaje: "
            "¿Qué estructura o columnas tiene el archivo? ¿Qué problemas específicos quiere limpiar? "
            "Sé breve, amigable y mantén el control de la entrevista."
        ))
        mensajes_con_instrucciones = [chat_system_prompt] + state["messages"]
        reply = llm.invoke(mensajes_con_instrucciones)
        return {"messages": [reply]}

    # --- FLUJO DE CONSOLIDACIÓN Y EJECUCIÓN DE ACCIÓN ---
    prompt_final = state.get("current_prompt") or ""
    log_mejoras = state.get("improvements_log") or []

    analisis_critico = (
        "\n".join(
            f"- {m['technique_used']} ({m['impact']}): {m['explanation']}"
            for m in log_mejoras
        )
        if log_mejoras
        else "No se registraron mejoras específicas."
    )

    # tech_stack/seniority ya vienen del propio optimizer (ver optimize_node/modify_node):
    # no hace falta una llamada LLM adicional solo para reempaquetar datos que ya están en el estado.
    ui_payload = UpdateOptimizerStateArgs(
        target_task=state.get("target_task") or "",
        tech_stack=state.get("tech_stack") or "Genérico",
        seniority=state.get("seniority") or "No especificado",
        prompt_optimizado=prompt_final,
        analisis_critico=analisis_critico,
    )

    # Construimos la llamada nativa a la acción del SDK de CopilotKit
    tool_call_id = "call_update_optimizer_state_chat"
    ai_tool_message = AIMessage(
        content="¡Hecho! He compilado toda nuestra conversación y he generado una estructura de prompt robusta. Puedes verla en el panel de la izquierda.",
        tool_calls=[{
            "name": "updateOptimizerState",
            "args": ui_payload.model_dump(),
            "id": tool_call_id
        }]
    )

    # IMPORTANTE: Para evitar el INCOMPLETE_STREAM en CopilotKit, retornamos únicamente la acción
    # y dejamos que el flujo se resuelva limpiamente sin saturar el canal de mensajes.
    return {"messages": [ai_tool_message]}

# ==========================================
# 5. ENRUTAMIENTOS Y CONDICIONALES CÍCLICOS
# ==========================================

def route_after_classify(state: PromptAgentState) -> str:
    intent = state.get("intent")
    if intent == "optimize_prompt":
        return "optimize"
    elif intent == "modify_prompt":
        return "modify"
    elif intent == "missing_info":
        return "ask"
    else:
        return "respond"

def route_after_evaluation(state: PromptAgentState) -> str:
    score = state.get("evaluation_score", 0)
    iterations = state.get("iterations", 0)
    
    if score < 80 and iterations < 3:
        return "optimize"
    return "respond"

builder = StateGraph(PromptAgentState)
builder.add_node("classify", classify_node)
builder.add_node("optimize", optimize_node)
builder.add_node("evaluate", evaluate_node)
builder.add_node("modify", modify_node)
builder.add_node("ask", ask_node)
builder.add_node("respond", respond_node)

builder.add_edge(START, "classify")
builder.add_conditional_edges(
    "classify",
    route_after_classify,
    ["optimize", "modify", "ask", "respond"]
)

builder.add_edge("optimize", "evaluate")
builder.add_edge("modify", "evaluate")

builder.add_conditional_edges(
    "evaluate",
    route_after_evaluation,
    ["optimize", "respond"]
)

builder.add_edge("ask", END)
builder.add_edge("respond", END)

graph = builder.compile(checkpointer=InMemorySaver())

if __name__ == "__main__":
    cfg = {"configurable": {"thread_id": "test_session"}}
    r = graph.invoke({"messages": [HumanMessage(content="Mejorame este prompt: haz un resumen de un texto")]}, config=cfg)
    print("\n--- PROMPT FINAL OPTIMIZADO EN MEMORIA ---")
    print(r.get("current_prompt"))
    print(f"\n--- CALIFICACIÓN DEL EVALUADOR: {r.get('evaluation_score')}/100 ---")
    print("\n--- RESPUESTA DEL AGENTE ---")
    print(r["messages"][-1].content)
