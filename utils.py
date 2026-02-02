import streamlit as st
from huggingface_hub import InferenceClient
import re
from unidecode import unidecode
import pickle
import os
from dotenv import load_dotenv
from pathlib import Path
from config import MODELS, ICONS, PROVIDERS, PROVIDER_TYPES, GREETING_PHRASES, TIMEOUT
from random import choice
from typing import Dict, List, Optional, Any, Union

# Load API Key ===========
def api_key(api_name: str) -> Optional[str]:
    """Load an API key from environment variables.
    
    Reads environment variables from the .env file and returns the value of the
    specified API key. If the key is not found or an error occurs, displays an
    error message in Streamlit and returns None.
    
    Args:
        api_name (str): Name of the environment variable for the API key to load.
                       Examples: 'HF_TOKEN', 'OPENAI_API_KEY', etc.
    
    Returns:
        str or None: The API key if found and loaded successfully,
                     or None if an error occurs.
    
    Raises:
        Displays error message via Streamlit (st.error) without raising an exception.
    
    Examples:
        >>> token = api_key('HF_TOKEN')
        >>> if token:
        ...     print("API key loaded successfully")
    """
    try:
        load_dotenv()
        api = os.getenv(api_name)

        return api

    except Exception as e:
        st.error(f'Error loading API key: {e}')
        
        return None

# Path ==========
def path_chat_files() -> Path:
    """Get or create the chat storage directory path.
    
    Returns the path to the 'chats' directory relative to the utils.py file.
    If the directory does not exist, creates it automatically.
    
    Returns:
        Path: Pathlib Path object pointing to the chats directory.
              Ensures the directory exists after execution.
    
    Examples:
        >>> chats_path = path_chat_files()
        >>> print(chats_path)
        /path/to/chats
    """
    chats_path = Path(__file__).parent / 'chats'
    chats_path.mkdir(exist_ok=True)

    return chats_path


# Files ==========
def read_chats(messages: List[Dict[str, str]], file_path: Path, key: str = 'messages') -> List[Any]:
    """Read and retrieve messages from a saved chat file.
    
    Searches for a pickle file corresponding to the first 20 characters of the
    first user message, deserializes the file, and returns the messages or a
    specific value from the saved dictionary.
    
    Args:
        messages (list): List of message dictionaries. Used to generate the name
                        of the file to be read. If empty, returns an empty list.
        file_path (Path): Path to the directory containing chat files.
        key (str, optional): Key of the deserialized dictionary to be returned.
                            Default is 'messages'. Can be 'messages' or 'message_name'.
    
    Returns:
        list: List of messages or values associated with the specified key.
              Returns an empty list [] if the file doesn't exist or an error occurs.
    
    Raises:
        Displays warning (st.warning) or error (st.error) messages in Streamlit.
    
    Examples:
        >>> messages = [{'role': 'user', 'content': 'Hello world'}]
        >>> chat_messages = read_chats(messages, chats_path)
    """
    try:
        if len(messages) == 0:
            return []
        
        message_name = return_message_name(messages)
        file_name = file_name_convert(message_name)

        with open(file_path / file_name, 'rb') as f:
            messages = pickle.load(f)

        return messages[key]

    except FileNotFoundError:
        st.warning(f'Chat file not found: {file_name}')
        return []
    
    except Exception as e:
        st.error(f'Error reading chat: {e}')
        return []
    
def save_chat(messages: List[Dict[str, str]], file_path: Path) -> Optional[bool]:
    """Save a chat history to a pickle file.
    
    Serializes the message list along with metadata information to a pickle file
    in the specified directory. The file name is derived from the first 20
    characters of the first user message.
    
    Args:
        messages (list): List of dictionaries containing the message history.
                        If empty, the function returns without saving.
        file_path (Path): Path to the directory where the file will be saved.
    
    Returns:
        bool: False if the message list is empty, None otherwise.
    
    Note:
        Creates a dictionary containing:
        - 'message_name': first 20 characters of the first user message
        - 'file_name': converted file name (no special characters)
        - 'messages': complete list of messages
    
    Examples:
        >>> messages = [{'role': 'user', 'content': 'Hello world'}]
        >>> save_chat(messages, chats_path)
    """
    if len(messages) == 0:
        return False
    
    message_name = return_message_name(messages)
    file_name = file_name_convert(message_name)

    save_file = {
        'message_name' : message_name,
        'file_name' : file_name,
        'messages' : messages
    }

    with open(file_path / file_name, 'wb') as f:
        pickle.dump(save_file, f)


def file_name_convert(message_name: str) -> str:
    """Convert a message to a valid and clean file name.
    
    Removes accents, special characters, and spaces, converting the string
    to lowercase. Ensures a safe and file system compatible file name.
    
    Args:
        message_name (str): Text containing the message or part of it to be converted.
    
    Returns:
        str: Clean file name in lowercase, containing only alphanumeric characters.
             Example: 'Hello World!' -> 'helloworld'
    
    Examples:
        >>> file_name_convert('Hello World!')
        'helloworld'
        >>> file_name_convert('Test-Message_123')
        'testmessage123'
    """
    file_name = unidecode(message_name)
    file_name = re.sub(r'\W+', '', file_name).lower()

    return file_name

def file_name_unconvert(file_name: str, file_path: Path) -> str:
    """Retrieve the original message name from a converted file name.
    
    Decodes the converted file name to obtain the original message name
    by reading the corresponding pickle file.
    
    Args:
        file_name (str): Converted file name (without extension).
        file_path (Path): Path to the directory containing the file.
    
    Returns:
        str: Original message name as it was saved in the pickle file.
    
    Examples:
        >>> original_name = file_name_unconvert('helloworld', chats_path)
        >>> print(original_name)
        'Hello World'
    """
    return read_message_file_name(file_name, file_path, key = 'message_name')
    
    
def read_message_file_name(file_name: str, file_path: Path, key: str = 'messages') -> Any:
    """Deserialize and return a specific value from a pickle chat file.
    
    Opens a pickle file at the specified path and returns the value associated
    with the provided key from the deserialized dictionary.
    
    Args:
        file_name (str): Name of the pickle file to read (without extension).
        file_path (Path): Path to the directory containing the file.
        key (str, optional): Dictionary key to be returned.
                            Default is 'messages'. Other options: 'message_name', 'file_name'.
    
    Returns:
        Any: Value stored under the specified key in the dictionary.
             Typically list for 'messages' or str for 'message_name'.
    
    Raises:
        FileNotFoundError: If the file does not exist.
        EOFError: If the pickle file is corrupted.
        KeyError: If the key does not exist in the dictionary.
    
    Examples:
        >>> messages = read_message_file_name('helloworld', chats_path, key='messages')
    """
    with open(file_path / file_name, 'rb') as f:
        messages = pickle.load(f)

    return messages[key]

def return_message_name(messages: List[Dict[str, str]]) -> str:
    """Extract the first 20 characters from the first user message.
    
    Iterates through the message list and returns the first 20 characters of
    the first message with role='user'. Used to generate descriptive file names
    for saved chats.
    
    Args:
        messages (list): List of dictionaries containing messages with structure
                        {'role': str, 'content': str}.
    
    Returns:
        str: The first 20 characters of the content from the first user message.
             Returns an empty string '' if no user message is found.
    
    Examples:
        >>> messages = [{'role': 'user', 'content': 'What is the capital of Brazil?'}]
        >>> return_message_name(messages)
        'What is the capital'
    """
    message_name = ''
    for message in messages:
        if message['role'] == 'user':
            message_name = message['content'][:20]
            break
    return message_name


# Chat ==========
def chat_list(file_path: Path) -> List[str]:
    """Return a list of all saved chats ordered by modification date.
    
    Gets all files in the chats directory and sorts them in descending order
    (most recent first) by last modification date (mtime_ns).
    
    Args:
        file_path (Path): Path to the directory containing chat files.
    
    Returns:
        list: List of strings with file names without extension (stems),
              ordered from most recent to oldest.
    
    Examples:
        >>> chats = chat_list(chats_path)
        >>> print(chats)
        ['helloworld', 'testmessage', 'anotherchat']
    """
    chats = list(file_path.glob('*'))
    chats = sorted(chats, key = lambda item: item.stat().st_mtime_ns, reverse=True)

    return [chat.stem for chat in chats]

def chat_select(file_name: Optional[str]) -> None:
    """Load a saved chat or clear the message history.
    
    Callback function for chat selection in Streamlit. If a file name is provided,
    loads the message history from the file. Otherwise, clears the session state.
    
    Args:
        file_name (str or None): Name of the chat file to be loaded.
                                If empty, falsy, or None, clears the history.
    
    Returns:
        None: Modifies st.session_state.messages directly.
    
    Examples:
        >>> chat_select('helloworld')  # Load the 'helloworld' chat
        >>> chat_select(None)          # Clear the history
    """
    if not file_name:
        st.session_state.messages = []
    else:
        chats_path = path_chat_files()
        messages = read_message_file_name(file_name, file_path = chats_path)
        st.session_state.messages = messages

def clear_chat() -> None:
    """Clear the message history from the current session.
    
    Removes all messages from the Streamlit session state,
    essentially starting a new blank chat.
    
    Returns:
        None: Modifies st.session_state.messages to an empty list.
    
    Examples:
        >>> clear_chat()  # New blank chat
    """
    st.session_state.messages = []

def delete_chat(chat_file: str, file_path: Path) -> None:
    """Delete a stored chat file.
    
    Removes a specific chat file from the file system.
    If the file doesn't exist, silently does nothing.
    Displays an error message if the operation fails.
    
    Args:
        chat_file (str): Name of the chat file to be deleted (without extension).
        file_path (Path): Path to the directory containing chat files.
    
    Returns:
        None: Executes the deletion with no return value.
    
    Raises:
        Displays error message (st.error) in Streamlit without raising an exception.
    
    Examples:
        >>> delete_chat('helloworld', chats_path)
    """
    try:
        file_full_path = file_path / chat_file
        if file_full_path.exists():
            os.remove(file_full_path)
    
    except Exception as e:
        st.error(f'Error deleting chat: {e}')



# Streamlit ==========
def st_page_config() -> None:
    """Configure the Streamlit page metadata and settings.
    
    Sets the page title to 'AI Chatbot' and applies the assistant icon as the page icon.
    This function should be called early in the app initialization to ensure proper
    page display in the browser tab and Streamlit interface.
    
    Returns:
        None: Modifies the Streamlit page configuration directly.
    
    Examples:
        >>> st_page_config()  # Page is now configured
    """
    st.set_page_config(page_title = 'AI Chatbot', page_icon = ICONS['assistant'])


def side_bar(chats_path: Path) -> Dict[str, Union[str, float, int]]:
    """Render the sidebar interface with navigation and model configuration controls.
    
    Constructs the complete sidebar layout including chat history management,
    model selection, inference parameters, and developer information. The sidebar
    serves as the main control panel for users to manage conversations and adjust
    AI model settings.
    
    Args:
        chats_path (Path): Path to the directory containing saved chat files.
    
    Returns:
        dict: Dictionary containing selected model parameters with keys:
              - 'model': Selected AI model name
              - 'provider': Inference provider
              - 'provider_type': Provider type (cheapest or fastest)
              - 'temperature': Temperature parameter
              - 'top_p': Nucleus sampling parameter
              - 'max_tokens': Maximum tokens for response
    
    Examples:
        >>> model_config = side_bar(chats_path)
        >>> print(model_config['model'])
    """
    with st.sidebar:
        st.title(f'{ICONS['assistant']} AI Chatbot')
        chats(chats_path)
        st.divider()
        model = model_params()
        st.divider()
        developer_info()
        
    return model

def chats(chats_path: Path) -> None:
    """Display chat history management interface in the sidebar.
    
    Renders the chat history section with a 'New Chat' button and a list of all
    saved conversations. Each chat entry displays the original message preview and
    provides options to load or delete the conversation. Chats are displayed in
    reverse chronological order (most recent first).
    
    Args:
        chats_path (Path): Path to the directory containing saved chat files.
    
    Returns:
        None: Renders UI elements directly to the Streamlit sidebar.
    
    Side Effects:
        - Creates 'New Chat' button that clears message history
        - Creates load buttons for each saved chat
        - Creates delete buttons for each saved chat with confirmation via rerun
        - Calls st.rerun() when a chat is deleted
    
    Examples:
        >>> chats(chats_path)  # Displays chat history in sidebar
    """
    st.markdown('### Chats')
    st.button(label = 'New Chat', on_click = clear_chat, use_container_width = True, icon = ICONS['Add'], type = 'primary')

    chats = chat_list(file_path = chats_path)
    for chat in chats:
        col1, col2 = st.columns([0.80, 0.20])
        
        with col1:             
            st.button(file_name_unconvert(chat, file_path = chats_path) + '...', on_click = chat_select, args = (chat, ), use_container_width = True, type='tertiary')

        with col2:
            if st.button(ICONS['Clear'], key = f'delete_{chat}', use_container_width = True, type='tertiary'):
                delete_chat(chat, file_path = chats_path)
                clear_chat()
                st.rerun()

def model_params() -> Dict[str, Union[str, float, int]]:
    """Create and collect AI model configuration parameters from user input.
    
    Builds an interactive Streamlit interface for users to select and configure
    the AI model settings. Allows customization of model selection, inference provider,
    and generation parameters. Includes a help popover explaining each parameter.
    
    Returns:
        dict: Dictionary containing model configuration with keys:
              - 'model': Selected model identifier string
              - 'provider': Inference provider (e.g., 'huggingface', 'openai')
              - 'provider_type': Optimization type (':cheapest' or ':fastest')
              - 'temperature': Float between 0.0 and 2.0, controls randomness
              - 'top_p': Float between 0.0 and 1.0, nucleus sampling parameter
              - 'max_tokens': Integer, maximum output length in tokens
    
    Side Effects:
        - Renders Streamlit UI components (selectboxes, sliders, number inputs)
        - Displays informational popover about parameters
    
    Examples:
        >>> config = model_params()
        >>> print(config['model'])
        'openai/gpt-oss-120b'
    """
    
    # Selecting AI Model
    st.markdown(f'### {ICONS['AI']} Models')
    model = st.selectbox(label ='Hugging Face', options = MODELS, index=0)

    col1, col2 = st.columns(2)
    with col1:
        provider = st.selectbox('Provider', options= PROVIDERS, index=len(PROVIDERS)-1)

    with col2:
        provider_type = st.selectbox('Type', options=PROVIDER_TYPES, index=0)

    #Link Hugging Face Inference Providers
    st.markdown(f'Hugging Face: [Inference Providers](https://huggingface.co/inference/models?search={model})', text_alignment='left')


    # Parameters
    st.markdown('### Parameters')

    temperature = st.slider('Temperature', min_value = 0.0, max_value = 2.0, value = 1.0, step = 0.05)
    top_p = st.slider('Top_p (nucleus sampling)', min_value = 0.0, max_value = 1.0, value = 0.90, step = 0.05)
    max_tokens = st.number_input('Max Tokens', step=10, min_value=0, value=4096)

    with st.popover(label = 'About', type = 'tertiary', use_container_width = True):
        st.markdown('## Temperature')
        st.markdown('The lower the value, the more deterministic and precise the output, the higher the value, the more creative and varied the responses.')
        
        st.markdown('## Top p')
        st.markdown('A probability threshold that keeps only the most likely tokens whose cumulative probability reaches p. Lower top_p values produce safer, more focused text, while higher values allow greater diversity.')
        
        st.markdown('## Max Tokens')
        st.markdown('The maximum number of tokens the model may generate in a single response. Setting this limits the length of the output and helps control cost and response time.')

    data = {
        'model': model,
        'provider' : provider,
        'provider_type' : provider_type,
        'temperature' : temperature,
        'top_p' : top_p,
        'max_tokens' : max_tokens
    }

    return data

def developer_info() -> None:
    """Display developer information and credits.
    
    Renders developer attribution with a link to the GitHub profile and a
    GitHub Codespaces badge. This function is typically called in the sidebar
    to provide credit and link to the project source.
    
    Returns:
        None: Renders markdown elements to the Streamlit interface.
    
    Examples:
        >>> developer_info()  # Displays developer credits
    """
    # Developer Info
    st.markdown('Developed by [@renato-perussi](https://github.com/renato-perussi)', text_alignment='center')


def ai_model(side_bar_: Dict[str, Union[str, float, int]], token: str) -> Optional[InferenceClient]:
    """Initialize and configure the Hugging Face InferenceClient for AI model communication.
    
    Creates an InferenceClient instance with the specified model, provider, and authentication
    token. The client is configured to communicate with the selected inference provider
    using the model specified in the side_bar configuration.
    
    Args:
        side_bar_ (dict): Model configuration dictionary containing:
                         - 'model': Base model identifier
                         - 'provider_type': Provider type suffix (':cheapest' or ':fastest')
                         - 'provider': Inference provider name
        token (str): API authentication token for the inference provider.
    
    Returns:
        InferenceClient or None: Configured InferenceClient instance ready for chat completion,
                                or None if initialization fails.
    
    Side Effects:
        - Displays error message via st.error() if initialization fails
        - Does not raise exceptions on error
    
    Examples:
        >>> client = ai_model(model_config, hugging_face_token)
        >>> if client:
        ...     response = client.chat_completion(messages)
    """
    try:
        if side_bar_['provider'] == 'auto':
            client = InferenceClient(
                model = side_bar_['model'] + side_bar_['provider_type'],
                token = token,
                provider = side_bar_['provider'],
                timeout = TIMEOUT
            )
        else:
            client = InferenceClient(
                model = side_bar_['model'],
                token = token,
                provider = side_bar_['provider'],
                timeout = TIMEOUT
            )

    except Exception as e:
        st.error(f'Error initializing model client: {e}')
        return
    
    return client

def start_chat(chats_path: Path) -> None:
    """Initialize and prepare the chat interface with history and greeting message.
    
    Sets up the chat session by displaying a greeting message, initializing the
    message history if it doesn't exist in session state, and loading any previously
    saved chat history from storage. This function prepares the application for
    user interaction.
    
    Args:
        chats_path (Path): Path to the directory containing saved chat files.
    
    Returns:
        None: Modifies st.session_state.messages directly.
    
    Side Effects:
        - Renders a centered markdown heading with greeting message
        - Initializes st.session_state.messages if not already present
        - Loads chat history from file if available
        - Selects random greeting phrase from GREETING_PHRASES
    
    Examples:
        >>> start_chat(chats_path)  # Chat interface is now ready
    """
    if 'messages' not in st.session_state: 
        st.session_state.messages = []

    # Reading Chat History
    st.session_state.messages = read_chats(messages = st.session_state.messages, file_path = chats_path)

    if len(st.session_state.messages) == 0:
        # Chat Title
        st.markdown(f'# {ICONS['assistant']} {choice(GREETING_PHRASES)}', text_alignment = 'center')
    
def write_chat() -> None:
    """Display the complete chat conversation history in the main interface.
    
    Iterates through all messages in the session state and renders them using
    Streamlit's chat message component. Each message is displayed with the
    appropriate role icon and formatted as markdown content.
    
    Returns:
        None: Renders chat messages directly to the Streamlit interface.
    
    Side Effects:
        - Reads from st.session_state.messages
        - Renders UI components for each message
    
    Examples:
        >>> st.session_state.messages = [{'role': 'user', 'content': 'Hello'}]
        >>> write_chat()  # Displays the message in the chat interface
    """
    for message in st.session_state.messages:
        with st.chat_message(name = message["role"], avatar= ICONS[message['role']]):
            st.markdown(message["content"])

def chat(client: InferenceClient, side_bar_: Dict[str, Union[str, float, int]], chats_path: Path) -> None:
    """Handle user input and orchestrate the chat interaction flow.
    
    Manages the complete chat cycle: capturing user input, displaying it,
    generating an AI response, appending both to message history, saving the
    conversation, and refreshing the interface. This function serves as the
    main interaction handler for the chatbot.
    
    Args:
        client (InferenceClient): Initialized Hugging Face InferenceClient instance
                                 for AI model communication.
        side_bar_ (dict): Model configuration dictionary containing parameters:
                         - 'model': Selected AI model
                         - 'provider': Inference provider
                         - 'temperature': Temperature setting
                         - 'top_p': Nucleus sampling parameter
                         - 'max_tokens': Maximum response tokens
        chats_path (Path): Path to the directory for saving chat files.
    
    Returns:
        None: Modifies st.session_state.messages and triggers UI updates.
    
    Side Effects:
        - Reads user input via st.chat_input()
        - Appends messages to st.session_state.messages
        - Saves chat to persistent storage
        - Calls st.rerun() to refresh the interface
    
    Examples:
        >>> chat(client, model_config, chats_path)  # Handles one user interaction
    """
    # User Input
    if prompt := st.chat_input("Ask anything"):

        with st.chat_message(name = 'user', avatar = ICONS['user']):
            st.markdown(prompt)

        chat_append('user', prompt)
        
        # AI Response
        response = ai_response(client, side_bar_)
        
        chat_append('assistant', response)

        # Save Chat History
        save_chat(messages = st.session_state.messages, file_path = chats_path)

        st.rerun()

def chat_append(type: str, message: str) -> None:
    """Append a message to the chat history in session state.
    
    Adds a new message dictionary to the st.session_state.messages list with
    the specified role and content. This function maintains the message structure
    required by the chat display and AI model functions.
    
    Args:
        type (str): The role of the message sender, typically 'user' or 'assistant'.
        message (str): The text content of the message.
    
    Returns:
        None: Modifies st.session_state.messages directly.
    
    Examples:
        >>> chat_append('user', 'What is the weather?')
        >>> chat_append('assistant', 'I cannot access weather data.')
    """
    st.session_state.messages.append({"role": type, "content": message})

def ai_response(client: InferenceClient, side_bar_: Dict[str, Union[str, float, int]]) -> Optional[str]:
    """Generate an AI response to the current conversation using the configured model.
    
    Communicates with the AI model via the InferenceClient to generate a response based
    on the complete message history. The response is streamed with a thinking spinner,
    displayed in the chat interface, and returned for further processing or storage.
    Handles special cases like thinking blocks from reasoning models.
    
    Args:
        client (InferenceClient): Configured Hugging Face InferenceClient instance
                                 for model communication.
        side_bar_ (dict): Model configuration dictionary containing:
                         - 'max_tokens': Maximum tokens for response generation
                         - 'temperature': Temperature parameter for generation
                         - 'top_p': Nucleus sampling parameter
    
    Returns:
        str or None: The generated response text if successful, or None if an error occurs.
                    Automatically removes thinking blocks (content between tags).
    
    Side Effects:
        - Displays spinner while generating response
        - Renders response in chat message component with assistant icon
        - Displays error message via st.error() if communication fails
        - Does not raise exceptions on error
    
    Examples:
        >>> response = ai_response(client, model_config)
        >>> print(response)
        'The capital of Brazil is Brasília.'
    """
    try:
        with st.spinner('Thinking...'):
            response = client.chat_completion(
                messages = st.session_state.messages,
                max_tokens = side_bar_['max_tokens'],
                temperature = side_bar_['temperature'],
                top_p= side_bar_['top_p']
            )

        response = response.choices[0].message.content

        if '</think>' in response:
            response = response.split('</think>')[-1]
    
    except Exception as e:
        st.error(f'Error communicating with AI: {e}')
        return

    # Writing Response
    with st.chat_message(name = 'assistant', avatar = ICONS['assistant']):
        st.markdown(response)
    
    return response