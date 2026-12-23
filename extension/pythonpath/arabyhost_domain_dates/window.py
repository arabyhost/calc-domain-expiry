"""The word after the work."""


def tell(context, frame, title, text, close):
    """A window of our own: the message box of LibreOffice puts the signs of an Arabic line on the wrong side"""
    create = context.ServiceManager.createInstanceWithContext
    lines = sum(1 + len(line) // 58 for line in text.split("\n"))
    model = create("com.sun.star.awt.UnoControlDialogModel", context)
    model.Title, model.Width, model.Height = title, 230, 10 * lines + 46
    label = model.createInstance("com.sun.star.awt.UnoControlFixedTextModel")
    label.PositionX, label.PositionY, label.Width, label.Height = 10, 10, 210, 10 * lines + 4
    label.MultiLine, label.NoLabel, label.Label = True, True, text
    model.insertByName("text", label)
    button = model.createInstance("com.sun.star.awt.UnoControlButtonModel")
    button.PositionX, button.PositionY, button.Width, button.Height = 168, model.Height - 22, 52, 14
    button.PushButtonType, button.DefaultButton, button.Label = 1, True, close
    model.insertByName("close", button)
    dialog = create("com.sun.star.awt.UnoControlDialog", context)
    dialog.setModel(model)
    dialog.createPeer(create("com.sun.star.awt.Toolkit", context), frame.getContainerWindow())
    outside, inside = frame.getContainerWindow().getPosSize(), dialog.getPosSize()
    dialog.setPosSize(max(0, (outside.Width - inside.Width) // 2), max(0, (outside.Height - inside.Height) // 3), 0, 0, 3)
    try:
        dialog.execute()
    finally:
        dialog.dispose()
