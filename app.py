from utils import api_key, path_chat_files, st_page_config, side_bar, start_chat, ai_model, write_chat, chat

def main():

    # Load API Key
    token = api_key('HF_TOKEN')

    # Files Path
    chats_path = path_chat_files()
    
    # Set Page Config
    st_page_config()

    # Starting Sidebar
    side_bar_ = side_bar(chats_path)

    #Starting AI Model
    client = ai_model(side_bar_, token)
        
    # Starting Chat History
    start_chat(chats_path)

    # Print Chat History
    write_chat()

    # Structure of the Chat: User Input and AI Response.
    chat(client, side_bar_, chats_path)

if __name__ == '__main__':
    main()