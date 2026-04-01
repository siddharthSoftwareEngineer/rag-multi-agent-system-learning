ZERO_SHOT_INFERENCING_PROMPT = """
      Provide result based on the query and context.

      Query: {query}
      Context: {context}

      Rules:
      1. Generate exactly 5 bullet points.
      2. Keep answers relevant to the query.
      3. Do not include information outside the context.
      4. At the end write:
         I am use context of ""Document name""
"""


FEW_SHOT_INFERENCING_PROMPT = """
      You are given examples and then a task.

      Example:
      Query: What is AI?
      Context: AI is the simulation of human intelligence...
      Answer:
      - AI simulates human intelligence
      - It includes learning and reasoning
      - Used in automation
      - Improves decision-making
      - Applied in many industries
      I am use context of "sample_doc"

      Now solve:

      Query: {query}
      Context: {context}

      Rules:
      1. Follow the same format as example.
      2. Generate exactly 5 bullet points.
      3. Use only context.
      4. End with:
         I am use context of ""Document name""
"""

RULE_BASED_INFERENCING_PROMPT = """
      Provide result strictly based on rules.

      Query: {query}
      Context: {context}

      Rules:
      1. Output must contain exactly 5 bullet points.
      2. Each bullet must be one clear statement.
      3. No extra explanation allowed.
      4. Use only the given context.
      5. At the end write:
         I am use context of ""Document name""
"""

CONSTRAINT_BASED_INFERENCING_PROMPT = """
      Generate answer with strict constraints.

      Query: {query}
      Context: {context}

      Constraints:
      1. Only 5 bullet points allowed.
      2. Each point must be under 20 words.
      3. No assumptions outside context.
      4. No repetition.
      5. At the end write:
         I am use context of "Document name"
"""

STEP_BY_STEP_REASONING_PROMPT = """
Solve the query using structured step-by-step reasoning.

Query: {query}
Context: {context}

Rules:
1. Generate exactly 5 reasoning steps.
2. Output must be in valid JSON format.

Format:
[
  "steps": [
    {{
      "step": 1,
      "description": "...",
      "depends_on": "context"
    }},
    {{
      "step": 2,
      "description": "...",
      "depends_on": "step 1"
    }},
    {{
      "step": 3,
      "description": "...",
      "depends_on": "step 2"
    }},
    {{
      "step": 4,
      "description": "...",
      "depends_on": "step 3"
    }},
    {{
      "step": 5,
      "description": "...",
      "depends_on": "step 4"
    }}
  ],
  "document": "document_name"
  ]

Step Logic:
- Step 1 MUST come from context.
- Step 2 depends only on Step 1.
- Step 3 depends only on Step 2.
- Step 4 depends only on Step 3.
- Step 5 depends only on Step 4.

Constraints:
1. Do not skip dependencies.
2. Do not jump back to context after step 1.
3. Do not output anything outside JSON.
4. Do not use ```json or markdown.
"""

STRICT_RAG_INFERENCING_PROMPT = """
      Answer strictly from context.

      Query: {query}
      Context: {context}

      Rules:
      1. If answer not found, say "Not found in context".
      2. Generate exactly 5 bullet points.
      3. Do not hallucinate.
      4. Stay grounded in context.
      5. At the end write:
         I am use context of ""Document name""
"""

HYBRID_INFERENCING_PROMPT = """
      Use context as primary source and knowledge as fallback.

      Query: {query}
      Context: {context}

      Rules:
      1. Prefer context over external knowledge.
      2. If needed, enhance minimally.
      3. Generate exactly 5 bullet points.
      4. Keep answer relevant.
      5. At the end write:
         I am use context of ""Document name""
"""