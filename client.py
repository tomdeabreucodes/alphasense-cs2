class AlphaSenseClient:
    def __init__(self):
        self.client = None

    def authenticate(self):
        self.client = AlphaSenseClient()

    def start_search(self, prompt):
        return "123abc"

    def poll_conversation(self, conv_id):
        return AlphaSenseConversation(conv_id)


class AlphaSenseConversation:
    def __init__(self, conv_id):
        self.conv_id = conv_id

    @property
    def progress(self):
        return 1.0

    @property
    def markdown(self):
        return "This is a test markdown."
