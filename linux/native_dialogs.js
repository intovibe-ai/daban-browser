// Inlined into the pinned ElectronDriver module by patch_dialogs.py.
// Electron 45's -run-dialog listener returns a promise that settles after GTK
// closes. CDP alone resumes the page while leaving that native window open.
function trackNativeDialogs(driver) {
    const contents = driver.contents;
    const [show, extra] = contents.listeners('-run-dialog');
    if (!show || extra)
        return; // Leave custom handlers untouched.

    const pending = new WeakMap();
    const run = (info, callback) => {
        const dialog = driver.dialogInfo;
        const closed = show.call(contents, info, callback);
        if (dialog && dialog.type === info.dialogType &&
            (dialog.type === 'confirm' || dialog.type === 'alert'))
            pending.set(dialog, closed);
        return closed;
    };
    contents.off('-run-dialog', show).on('-run-dialog', run);

    return {
        async close(dialog) {
            const closed = pending.get(dialog);
            if (!closed || contents.isDestroyed())
                return;
            // Aborting suppresses Electron's own answer. Let CDP deliver the
            // requested result only after GTK is ready for the next dialog.
            contents.emit('-cancel-dialogs');
            let timer;
            try {
                await Promise.race([closed, new Promise((_, reject) => {
                    timer = setTimeout(() => reject(new ActionError('command_outcome_unknown',
                        'Timed out closing the native dialog')), 3000);
                })]);
            } finally {
                clearTimeout(timer);
                pending.delete(dialog);
            }
        },
        dispose() {
            if (!contents.isDestroyed())
                contents.off('-run-dialog', run).on('-run-dialog', show);
            driver.nativeDialogs = undefined;
        },
    };
}
