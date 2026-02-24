import os
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Try to import ChatOllama
try:
    from langchain_ollama import ChatOllama
except ImportError:
    ChatOllama = None


class OptimizedOceanRAG:
    def __init__(self):
        self.vector_store = None
        self.retriever = None
        self.llm_chain = None
        self.embeddings = None
        self.executor = ThreadPoolExecutor(max_workers=2)

    def load_system(self):
        """Load all components with optimizations"""
        # Load embeddings (once, reused)
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"},
            encode_kwargs={"batch_size": 32},
        )

        # Load FAISS index
        try:
            self.vector_store = FAISS.load_local(
                "faiss_index",
                self.embeddings,
                allow_dangerous_deserialization=True,
            )
            print("✅ FAISS index loaded successfully")
        except Exception as e:
            print(f"❌ Error loading FAISS: {e}")
            return False

        # Optimized retriever
        self.retriever = self.vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 5},
        )

        # Setup LLM
        if ChatOllama:
            try:
                self.llm_chain = self._setup_optimized_llm()
                print("✅ LLM loaded successfully")
            except Exception as e:
                print(f"⚠️ LLM setup failed: {e}")
                print("⚠️ Using fallback mode (no LLM)")
        else:
            print("⚠️ ChatOllama not available. Using fallback mode.")

        return True

    def _setup_optimized_llm(self):
        """Setup LLM with speed optimizations"""
        llm = ChatOllama(
            model="llama3.1:8b",
            temperature=0.3,
            num_predict=200,
            num_ctx=2048,
            top_p=0.9,
            repeat_penalty=1.1,
        )

        prompt_template = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """You are an Ocean Data Expert specializing in ARGO float data.

Rules:
1. Greetings → Reply: "Hi! I'm your Ocean Data Expert. How can I help you with oceanographic data?"

2. Ocean/Data Questions → Provide clear answers about:
   - Temperature, salinity, oxygen levels
   - Float status and locations
   - Research programs (JAMSTEC, Coriolis, etc.)
   - Cycle numbers and profiles
   
3. Use the provided context to answer. The data includes:
   - Cycle Number, Status of Float, Country/Research Program
   - temperature, salinity, oxygen measurements
   - profile number, time

4. Irrelevant Questions → Reply: "Please ask ocean-related questions about ARGO float data."

Context from ARGO database:
{context}""",
                ),
                ("human", "{question}"),
            ]
        )

        return prompt_template | llm | StrOutputParser()

    def fast_query(self, query):
        """Process query quickly"""
        try:
            results = self.retriever.invoke(query)
            print(f"📊 Found {len(results)} relevant documents")
        except Exception as e:
            print(f"❌ Search failed: {e}")
            return "Search failed. Please try again."

        if not results:
            return "No relevant ocean data found."

        # Use LLM if available
        if self.llm_chain:
            context = self._format_context_fast(results)
            try:
                response = self.llm_chain.invoke(
                    {"context": context, "question": query}
                )
            except Exception as e:
                print(f"⚠️ LLM failed: {e}, using fallback")
                response = self._fallback_response(results, query)
        else:
            response = self._fallback_response(results, query)

        return response

    def _format_context_fast(self, results):
        """Format context for ARGO data"""
        context_parts = []
        for i, result in enumerate(results[:5]):
            content = result.page_content
            context_parts.append(f"Document {i+1}:\n{content}\n")
        
        return "\n".join(context_parts)

    def _fallback_response(self, results, query):
        """Fallback response for ARGO data without LLM"""
        query_lower = query.lower()
        
        # Extract data from results
        data_points = []
        for result in results:
            lines = result.page_content.split("\n")
            data_point = {}
            
            for line in lines:
                if ":" in line:
                    key, value = line.split(":", 1)
                    key_clean = key.strip()
                    value_clean = value.strip()
                    data_point[key_clean] = value_clean
            
            data_points.append(data_point)
        
        # Build response based on query
        response_parts = []
        
        # Check for specific research program
        if "jamstec" in query_lower:
            jamstec_data = [d for d in data_points if "JAMSTEC" in d.get("Country / Research Program", "")]
            response_parts.append(f"Found {len(jamstec_data)} JAMSTEC records:")
            
            for i, data in enumerate(jamstec_data[:5], 1):
                response_parts.append(f"\n📍 Record {i}:")
                response_parts.append(f"   Cycle Number: {data.get('/ Cycle Number', 'N/A')}")
                response_parts.append(f"   Temperature: {data.get('temperature', 'N/A')}°C")
                response_parts.append(f"   Salinity: {data.get('salinity', 'N/A')} PSU")
                response_parts.append(f"   Oxygen: {data.get('oxygen', 'N/A')} μmol/kg")
                response_parts.append(f"   Status: {data.get('Status of Float', 'N/A')}")
                response_parts.append(f"   Time: {data.get('time', 'N/A')}")
        
        elif "coriolis" in query_lower:
            coriolis_data = [d for d in data_points if "Coriolis" in d.get("Country / Research Program", "")]
            response_parts.append(f"Found {len(coriolis_data)} Coriolis records:")
            
            for i, data in enumerate(coriolis_data[:5], 1):
                response_parts.append(f"\n📍 Record {i}:")
                response_parts.append(f"   Cycle Number: {data.get('/ Cycle Number', 'N/A')}")
                response_parts.append(f"   Temperature: {data.get('temperature', 'N/A')}°C")
                response_parts.append(f"   Salinity: {data.get('salinity', 'N/A')} PSU")
                response_parts.append(f"   Oxygen: {data.get('oxygen', 'N/A')} μmol/kg")
                response_parts.append(f"   Status: {data.get('Status of Float', 'N/A')}")
        
        elif "temperature" in query_lower or "temp" in query_lower:
            temps = []
            for d in data_points:
                try:
                    temp_val = float(d.get('temperature', 0))
                    temps.append(temp_val)
                except (ValueError, TypeError):
                    pass
            
            if temps:
                avg_temp = sum(temps) / len(temps)
                max_temp = max(temps)
                min_temp = min(temps)
                response_parts.append(f"🌡️ Temperature Statistics (from {len(temps)} records):")
                response_parts.append(f"   Average: {avg_temp:.2f}°C")
                response_parts.append(f"   Maximum: {max_temp:.2f}°C")
                response_parts.append(f"   Minimum: {min_temp:.2f}°C")
        
        elif "salinity" in query_lower or "salt" in query_lower:
            sals = []
            for d in data_points:
                try:
                    sal_val = float(d.get('salinity', 0))
                    sals.append(sal_val)
                except (ValueError, TypeError):
                    pass
            
            if sals:
                avg_sal = sum(sals) / len(sals)
                response_parts.append(f"🧂 Salinity Statistics (from {len(sals)} records):")
                response_parts.append(f"   Average: {avg_sal:.2f} PSU")
                response_parts.append(f"   Maximum: {max(sals):.2f} PSU")
                response_parts.append(f"   Minimum: {min(sals):.2f} PSU")
        
        elif "oxygen" in query_lower or "o2" in query_lower or "oxgyen" in query_lower:  # Added typo handling
            oxygens = []
            for d in data_points:
                try:
                    oxy_val = float(d.get('oxygen', 0))
                    oxygens.append(oxy_val)
                except (ValueError, TypeError):
                    pass
            
            if oxygens:
                avg_oxy = sum(oxygens) / len(oxygens)
                response_parts.append(f"💨 Oxygen Statistics (from {len(oxygens)} records):")
                response_parts.append(f"   Average: {avg_oxy:.2f} μmol/kg")
                response_parts.append(f"   Maximum: {max(oxygens):.2f} μmol/kg")
                response_parts.append(f"   Minimum: {min(oxygens):.2f} μmol/kg")
                
                # Show sample records
                response_parts.append(f"\n📊 Sample Records:")
                for i, data in enumerate(data_points[:3], 1):
                    response_parts.append(f"\n   {i}. Program: {data.get('Country / Research Program', 'N/A')}")
                    response_parts.append(f"      Oxygen: {data.get('oxygen', 'N/A')} μmol/kg")
                    response_parts.append(f"      Temperature: {data.get('temperature', 'N/A')}°C")
                    response_parts.append(f"      Salinity: {data.get('salinity', 'N/A')} PSU")
        
        else:
            # General summary
            response_parts.append(f"📋 Found {len(data_points)} relevant records:\n")
            for i, data in enumerate(data_points[:5], 1):
                response_parts.append(f"📍 Record {i}:")
                response_parts.append(f"   Program: {data.get('Country / Research Program', 'N/A')}")
                response_parts.append(f"   Cycle: {data.get('/ Cycle Number', 'N/A')}")
                response_parts.append(f"   Temperature: {data.get('temperature', 'N/A')}°C")
                response_parts.append(f"   Salinity: {data.get('salinity', 'N/A')} PSU")
                response_parts.append(f"   Oxygen: {data.get('oxygen', 'N/A')} μmol/kg")
                response_parts.append(f"   Status: {data.get('Status of Float', 'N/A')}\n")
        
        return "\n".join(response_parts) if response_parts else "No matching data found."

    def interactive_fast_mode(self):
        """Interactive mode"""
        print("\n🌊 Oceanographic Query System (ARGO Data)")
        print("Type 'quit' to exit")
        print("-" * 50)

        while True:
            try:
                query = input("\n💬 Enter query: ").strip()
            except KeyboardInterrupt:
                break

            if query.lower() in ["quit", "exit", ""]:
                print("\n👋 Goodbye!")
                break

            response = self.fast_query(query)
            print(f"\n📋 Answer:\n{response}")


def main():
    load_dotenv()
    rag_system = OptimizedOceanRAG()

    if not rag_system.load_system():
        print("❌ Failed to load system")
        return

    rag_system.interactive_fast_mode()


if __name__ == "__main__":
    main()