import { useEffect, useState } from 'react';
import { isEmpty } from 'ramda';
import { useTranslation } from 'react-i18next';

import CommandSelector from '../../command-selector';
import ItemSelect from '../../item-select';
import request from '../../../../../utils/request';
import { getActionAndCommand } from '../../../utils';

const SelectPhoneAudio = ({
  actionData,
  handleActionDataChange,
}) => {
  const { t } = useTranslation();
  const [phones, setPhones] = useState([]);
  const { command = {} } = getActionAndCommand(actionData);

  useEffect(() => {
    request('phoneAudioStatus').then(({ result }) => setPhones(result?.phones || []));
  }, []);

  return (
    <>
      <CommandSelector actionData={actionData} handleActionDataChange={handleActionDataChange} />
      {!isEmpty(command) && command === 'phoneAudioSelect' &&
        <ItemSelect
          label={t('phone-audio.title')}
          onChange={(value) => handleActionDataChange('phone_audio', 'phoneAudioSelect', { phone: value })}
          options={[
            ...phones.map(({ id, name }) => ({ value: id, label: name })),
            { value: 'auto', label: t('phone-audio.auto') },
            { value: 'off', label: t('phone-audio.off') },
          ]}
          value={actionData.command.args.phone}
        />
      }
    </>
  );
};

export default SelectPhoneAudio;
