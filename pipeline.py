# from agents import build_reader_agent , build_search_agent , writer_chain, critic_chain

# def  run_research_pipeline(topic:str) ->dict:
#     state= {}
#     #search agent working
#     print("\n"+ " ="*50)
#     print("Step 1: Search agent is working...")
#     print("="*50)

#     search_agent= build_search_agent()
#     search_result= search_agent.invoke({
#         "messages":[("user",f"find recent,reliable,and detailed information about: {topic}")]
#     })

#     state["search_results"]=search_result['messages'][-1].content

#     print("\n Search Result",state['search_results'])

#     #Step 2
#     print("\n"+ " ="*50)
#     print("Step 2: Reader agent is scraping top resources...")
#     print("="*50)

#     reader_agent= build_reader_agent()
#     reader_result=reader_agent.invoke({
#          "messages": [("user",
#             f"Based on the following search results about '{topic}', "
#             f"pick the most relevant URL and scrape it for deeper content.\n\n"
#             f"Search Results:\n{state['search_results'][:800]}"
#          )]
#     })

#     state['scraped_content'] = reader_result['messages'][-1].content

#     print("\nScrapped Content\n",state['scraped_content'])


#     #Step 3:- Writer Chain
#     print("\n"+ " ="*50)
#     print("Step 3: Writer is drafting the report...")
#     print("="*50)

#     reasearch_combined=(
#         f"SEARCH RESULTS: \n{state['search_results']} \n\n"
#         f"DETAILED SCRAPPED CONTENT: \n{state['scraped_content']}"
#     )

#     state["report"]=writer_chain.invoke({
#         "topic": topic,
#         "research": reasearch_combined
#     })

#     print("\n Final Report\n",state['report'])

#     #Critic report
#     print("\n"+ " ="*50)
#     print("Step 4: Critic is reviewing the report...")
#     print("="*50)

#     state["feedback"]=critic_chain.invoke({
#         "report":state["report"]
#     })

#     print("\n crictic report \n",state["feedback"])

#     return state

# if __name__=="__main__":
#     topic=input("\nEnter a research topic: ")
#     run_research_pipeline(topic)
import time
from agents import build_search_agent, build_reader_agent, build_writer_chain, build_critic_chain


def run_research_pipeline(topic: str) -> dict:
    state = {}

    # Step 1: Search agent
    print("\n" + " =" * 50)
    print("Step 1: Search agent is working...")
    print("=" * 50)

    search_agent = build_search_agent()
    search_result = search_agent.invoke({
        "messages": [("user", f"find recent, reliable, and detailed information about: {topic}")]
    })
    state["search_results"] = search_result["messages"][-1].content
    print("\n Search Result", state["search_results"])

    time.sleep(15)

    # Step 2: Reader agent (pass full search_results so URLs are not cut off)
    print("\n" + " =" * 50)
    print("Step 2: Reader agent is scraping top resources...")
    print("=" * 50)

    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
        "messages": [(
            "user",
            f"Based on the following search results about '{topic}', "
            f"pick the most relevant URL and scrape it for deeper content.\n\n"
            f"Search Results:\n{state['search_results']}"
        )]
    })
    state["scraped_content"] = reader_result["messages"][-1].content
    print("\nScrapped Content\n", state["scraped_content"])

    time.sleep(15)

    # Step 3: Writer Chain
    print("\n" + " =" * 50)
    print("Step 3: Writer is drafting the report...")
    print("=" * 50)

    reasearch_combined = (
        f"SEARCH RESULTS: \n{state['search_results']} \n\n"
        f"DETAILED SCRAPPED CONTENT: \n{state['scraped_content']}"
    )

    writer_chain = build_writer_chain()
    state["report"] = writer_chain.invoke({
        "topic": topic,
        "research": reasearch_combined
    })
    print("\n Final Report\n", state["report"])

    time.sleep(15)

    # Step 4: Critic Chain
    print("\n" + " =" * 50)
    print("Step 4: Critic is reviewing the report...")
    print("=" * 50)

    critic_chain = build_critic_chain()
    state["feedback"] = critic_chain.invoke({
        "report": state["report"]
    })
    print("\n crictic report \n", state["feedback"])

    return state


if __name__ == "__main__":
    topic = input("\nEnter a research topic: ")
    run_research_pipeline(topic)