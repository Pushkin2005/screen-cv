import json

class LLMScreener:
    """Invokes LLM API to perform semantic resume matching and compute candidate fit scores."""
    
    def __init__(self, api_key: str, model_name: str = "gpt-4o-mini"):
        self.api_key = api_key
        self.model_name = model_name

    def evaluate_resume(self, resume_text: str, job_description: str) -> dict:
        """
        Compares candidate resume against job description and rates fit on a 1-10 scale with justification.
        """
        if not self.api_key:
            return {
                "match_score": 5.0,
                "fit_verdict": "API Key Required",
                "strengths": ["Resume text extracted successfully"],
                "gaps": ["LLM evaluation skipped (Missing API Key)"],
                "justification": "API key was not supplied. Please configure OPENAI_API_KEY to enable automated semantic scoring."
            }

        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)

            system_prompt = (
                "You are an expert recruitment AI. "
                "Analyze resumes objectively against job descriptions and return structured JSON output."
            )
            
            user_prompt = f"""
Compare the following resume with this job description and rate fit on 1-10 with justification.

### Job Description:
{job_description}

### Candidate Resume:
{resume_text}

### Output Requirements:
1. Rate candidate fit on a scale from 1.0 to 10.0.
2. Provide a fit verdict: 'Strong Match', 'Moderate Match', or 'Low Match'.
3. Extract candidate strengths relevant to the role.
4. Identify candidate skills or experience gaps.
5. Provide a detailed 2-3 sentence justification explaining the score rating.

Return strictly valid JSON with these keys:
{{
  "match_score": 8.5,
  "fit_verdict": "Strong Match",
  "strengths": ["Strong Python experience", "Hands-on PyTorch knowledge"],
  "gaps": ["Lacks Kubernetes production experience"],
  "justification": "The candidate matches 85% of core technical requirements, showcasing deep machine learning experience."
}}
"""

            response = client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.2
            )

            result = json.loads(response.choices[0].message.content)
            return result

        except Exception as e:
            return {
                "match_score": 0.0,
                "fit_verdict": "Evaluation Error",
                "strengths": [],
                "gaps": [str(e)],
                "justification": f"Failed to perform LLM analysis: {str(e)}"
            }