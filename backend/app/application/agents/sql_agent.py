import logging
import re
from typing import Dict, Any
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.application.agents.base_agent import BaseAgent
from app.application.interfaces.llm import ILLMService

logger = logging.getLogger(__name__)

class SQLAgent(BaseAgent):
    def __init__(self, llm_service: ILLMService, db_session: AsyncSession):
        super().__init__(
            name="SQL Agent",
            description="Executes secure analytical SQL queries against the platform's metadata database.",
            llm_service=llm_service
        )
        self.db = db_session

    async def run(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("SQL Agent generating database query...")
        
        schema_info = (
            "Available Tables:\n"
            "1. users (id, email, full_name, role, is_active, created_at)\n"
            "2. documents (id, title, file_path, file_size, mime_type, status, uploaded_by_id, created_at)\n"
            "3. document_chunks (id, document_id, chunk_index, content, vector_id)\n"
            "4. conversations (id, title, user_id, created_at)\n"
            "5. messages (id, conversation_id, sender, content, latency_ms, token_count, cost, created_at)\n"
            "6. audit_logs (id, user_id, action, resource, details, ip_address, created_at)\n"
        )
        
        system_prompt = (
            "You are a Senior SQL Query Generator for PostgreSQL.\n"
            f"Here is the database schema:\n{schema_info}\n"
            "Based on the user's analytical query, generate a valid SQL query.\n"
            "Guidelines:\n"
            "- Only write read-only SELECT statements.\n"
            "- Return ONLY raw SQL inside ```sql codeblocks.\n"
            "- Do not run updating operations (INSERT/UPDATE/DELETE/DROP).\n"
            "- Optimize the query for PostgreSQL."
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query}
        ]

        llm_response = await self.llm_service.generate_response(messages)
        
        sql_match = re.search(r"```sql\s*(.*?)\s*```", llm_response, re.DOTALL | re.IGNORECASE)
        sql_query = sql_match.group(1).strip() if sql_match else llm_response.strip()
        
        clean_sql = re.sub(r"\s+", " ", sql_query).lower()
        forbidden_keywords = ["insert", "update", "delete", "drop", "alter", "truncate", "create table", "grant"]
        
        if not clean_sql.strip().startswith("select"):
            return {
                "agent_name": self.name,
                "status": "failed",
                "output": "Security Violation: SQL Agent is restricted to SELECT statements only."
            }
            
        for keyword in forbidden_keywords:
            if re.search(rf"\b{keyword}\b", clean_sql):
                return {
                    "agent_name": self.name,
                    "status": "failed",
                    "output": f"Security Violation: Query uses forbidden command: {keyword}."
                }
                
        logger.info(f"SQL Agent executing query: {sql_query}")
        
        try:
            result = await self.db.execute(text(sql_query))
            rows = result.fetchall()
            keys = result.keys()
            
            if not rows:
                return {
                    "agent_name": self.name,
                    "status": "success",
                    "output": "No records found matching query.",
                    "artifacts": {"sql": sql_query, "data": []}
                }
                
            headers = list(keys)
            markdown_table = "| " + " | ".join(headers) + " |\n"
            markdown_table += "| " + " | ".join(["---"] * len(headers)) + " |\n"
            
            data_list = []
            for row in rows:
                row_dict = dict(zip(headers, row))
                data_list.append(row_dict)
                row_str = " | ".join([str(val) if val is not None else "" for val in row])
                markdown_table += "| " + row_str + " |\n"
                
            explanation_prompt = (
                "You are an analytical assistant. Explain the following database output to the user:\n\n"
                f"SQL Query Executed:\n{sql_query}\n\n"
                f"Results:\n{markdown_table}"
            )
            
            explanation = await self.llm_service.generate_response([
                {"role": "system", "content": "Explain tabular statistics concisely."},
                {"role": "user", "content": explanation_prompt}
            ])
            
            return {
                "agent_name": self.name,
                "status": "success",
                "output": f"{explanation}\n\n### Raw Query Result:\n{markdown_table}",
                "artifacts": {"sql": sql_query, "data": data_list}
            }
        except Exception as e:
            logger.error(f"SQL Agent DB execution failed: {e}")
            return {
                "agent_name": self.name,
                "status": "failed",
                "output": f"Database execution error: {str(e)}",
                "artifacts": {"sql": sql_query}
            }