import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';

import request from '../../api/request';
import CardsForm from './form';
import {
  buildActionData,
  findActionByCommand,
  findCommandByCardAction,
} from './utils';

const CardsEdit = () => {
  const { t } = useTranslation();
  const { cardId } = useParams();
  const [actionData, setActionData] = useState({});

  useEffect(() => {
    const loadCardList = async () => {
      if (cardId) {
        const { result, error } = await request('cardsList');

        if (result && result[cardId]) {
          const { action: cardAction, args } = result[cardId];
          const command = findCommandByCardAction(cardAction, args);
          const action = findActionByCommand(command);
          const actionData = buildActionData(action, command, args);

          setActionData(actionData);
        }

        if (error) {
          console.error(error);
        }
      }
    }

    loadCardList();
  }, [cardId]);

  return (
    <CardsForm
      title={t('cards.edit.edit-card')}
      cardId={cardId}
      actionData={actionData}
      setActionData={setActionData}
    />
  );
};

export default CardsEdit;
